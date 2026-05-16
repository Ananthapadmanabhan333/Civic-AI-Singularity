resource "azurerm_virtual_network" "this" {
  name                = var.vnet_name
  location            = var.location
  resource_group_name = var.resource_group_name
  address_space       = var.vnet_address_space
  tags                = var.tags
}

# ── Subnets ─────────────────────────────────────────────────────
resource "azurerm_subnet" "this" {
  for_each = var.subnets

  name                 = each.key
  resource_group_name  = var.resource_group_name
  virtual_network_name = azurerm_virtual_network.this.name
  address_prefixes     = each.value.address_prefixes

  dynamic "delegation" {
    for_each = each.value.delegation != null ? [1] : []
    content {
      name = "delegation"
      service_delegation {
        name    = each.value.delegation
        actions = ["Microsoft.Network/virtualNetworks/subnets/join/action"]
      }
    }
  }
}

resource "azurerm_subnet_service_endpoint_storage_policy" "storage_endpoint" {
  name                = "civic-storage-endpoint-policy"
  resource_group_name = var.resource_group_name
  location            = var.location

  definition {
    name            = "AllowAzureStorage"
    description     = "Allow Azure Storage access"
    service         = "Microsoft.Storage"
    service_resources = ["*"]
  }
}

# ── Network Security Groups ─────────────────────────────────────
resource "azurerm_network_security_group" "this" {
  for_each = var.subnets

  name                = "nsg-${each.key}"
  location            = var.location
  resource_group_name = var.resource_group_name
  tags                = var.tags
}

resource "azurerm_subnet_network_security_group_association" "this" {
  for_each = var.subnets

  subnet_id                 = azurerm_subnet.this[each.key].id
  network_security_group_id = azurerm_network_security_group.this[each.key].id
}

# ── NSG Rules ───────────────────────────────────────────────────
resource "azurerm_network_security_rule" "allow_internal" {
  for_each = var.subnets

  name                        = "AllowInternalInbound"
  priority                    = 100
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "*"
  source_port_range           = "*"
  destination_port_range      = "*"
  source_address_prefix       = "VirtualNetwork"
  destination_address_prefix  = "VirtualNetwork"
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.this[each.key].name
}

resource "azurerm_network_security_rule" "allow_azure_lb" {
  for_each = var.subnets

  name                        = "AllowAzureLoadBalancerInbound"
  priority                    = 101
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "*"
  source_port_range           = "*"
  destination_port_range      = "*"
  source_address_prefix       = "AzureLoadBalancer"
  destination_address_prefix  = "*"
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.this[each.key].name
}

# ── Azure Firewall ──────────────────────────────────────────────
resource "azurerm_public_ip" "firewall" {
  count               = var.firewall_enabled ? 1 : 0
  name                = "pip-civic-firewall"
  location            = var.location
  resource_group_name = var.resource_group_name
  allocation_method   = "Static"
  sku                 = "Standard"
  tags                = var.tags
}

resource "azurerm_firewall" "this" {
  count               = var.firewall_enabled ? 1 : 0
  name                = "fw-civic-platform"
  location            = var.location
  resource_group_name = var.resource_group_name
  sku_tier            = var.firewall_sku_tier
  sku_name            = "AZFW_VNet"
  tags                = var.tags

  ip_configuration {
    name                 = "configuration"
    subnet_id            = azurerm_subnet.this["AzureFirewallSubnet"].id
    public_ip_address_id = azurerm_public_ip.firewall[0].id
  }

  dynamic "management_ip_configuration" {
    for_each = var.firewall_sku_tier == "Premium" ? [1] : []
    content {
      name                 = "management"
      subnet_id            = azurerm_subnet.this["AzureFirewallManagementSubnet"].id
      public_ip_address_id = azurerm_public_ip.firewall[0].id
    }
  }
}

resource "azurerm_firewall_network_rule_collection" "allow_internal" {
  count               = var.firewall_enabled ? 1 : 0
  name                = "AllowInternal"
  azure_firewall_name = azurerm_firewall.this[0].name
  resource_group_name = var.resource_group_name
  priority            = 100
  action              = "Allow"

  rule {
    name                  = "AllowVNetToVNet"
    source_addresses      = var.vnet_address_space
    destination_ports     = ["*"]
    destination_addresses = var.vnet_address_space
    protocols             = ["Any"]
  }
}

resource "azurerm_firewall_application_rule_collection" "allow_aks" {
  count               = var.firewall_enabled ? 1 : 0
  name                = "AllowAKS"
  azure_firewall_name = azurerm_firewall.this[0].name
  resource_group_name = var.resource_group_name
  priority            = 100
  action              = "Allow"

  rule {
    name        = "AllowAKSEgress"
    source_addresses = try(var.subnets["services"].address_prefixes, var.subnets["system"].address_prefixes)
    protocols {
      port = "443"
      type = "Https"
    }
    target_fqdns = [
      "*.azurecr.io",
      "*.mcr.microsoft.com",
      "*.docker.io",
      "*.docker.com",
      "*.quay.io",
      "*.gcr.io",
      "*.github.com",
      "*.githubusercontent.com",
      "*.azureedge.net",
      "*.windows.net",
      "*.azure.com",
      "login.microsoftonline.com",
      "management.azure.com",
      "sts.windows.net",
      "dc.services.visualstudio.com",
      "*.opinsights.azure.com",
      "*.oms.opinsights.azure.com",
      "*.monitoring.azure.com",
      "data.policy.core.windows.net",
      "store.policy.core.windows.net",
    ]
  }
}

# ── Private DNS Zones ───────────────────────────────────────────
resource "azurerm_private_dns_zone" "this" {
  for_each = var.private_dns_zones

  name                = each.value.name
  resource_group_name = var.resource_group_name
  tags                = var.tags
}

resource "azurerm_private_dns_zone_virtual_network_link" "this" {
  for_each = {
    for k, v in var.private_dns_zones : k => v
    if v.vnet_link_enabled
  }

  name                  = "${each.key}-vnet-link"
  resource_group_name   = var.resource_group_name
  private_dns_zone_name = azurerm_private_dns_zone.this[each.key].name
  virtual_network_id    = azurerm_virtual_network.this.id
  registration_enabled  = try(each.value.registration_enabled, false)
  tags                  = var.tags
}

# ── Outputs ─────────────────────────────────────────────────────
output "vnet_id" {
  value = azurerm_virtual_network.this.id
}

output "vnet_name" {
  value = azurerm_virtual_network.this.name
}

output "subnet_ids" {
  value = {
    for k, subnet in azurerm_subnet.this : k => subnet.id
  }
}

output "firewall_id" {
  value = try(azurerm_firewall.this[0].id, null)
}

output "firewall_private_ip" {
  value = try(azurerm_firewall.this[0].ip_configuration[0].private_ip_address, null)
}

output "private_dns_zone_ids" {
  value = {
    for k, zone in azurerm_private_dns_zone.this : k => zone.id
  }
}

output "network_security_group_ids" {
  value = {
    for k, nsg in azurerm_network_security_group.this : k => nsg.id
  }
}
