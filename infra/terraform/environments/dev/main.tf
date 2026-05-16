locals {
  environment = "dev"
  location    = "eastus2"
  tags = {
    environment = local.environment
    managed-by  = "terraform"
    project     = "civic-ai"
    cost-center = "development"
  }
}

# ── Resource Group ──────────────────────────────────────────────
resource "azurerm_resource_group" "this" {
  name     = "rg-civic-platform-${local.environment}"
  location = local.location
  tags     = local.tags
}

# ── Managed Identity ────────────────────────────────────────────
resource "azurerm_user_assigned_identity" "aks" {
  name                = "id-civic-aks-${local.environment}"
  resource_group_name = azurerm_resource_group.this.name
  location            = local.location
  tags                = local.tags
}

# ── Azure Container Registry ───────────────────────────────────
resource "azurerm_container_registry" "this" {
  name                = "civicacr${local.environment}"
  resource_group_name = azurerm_resource_group.this.name
  location            = local.location
  sku                 = "Standard"
  admin_enabled       = false
  tags                = local.tags
}

# ── Key Vault ───────────────────────────────────────────────────
resource "azurerm_key_vault" "this" {
  name                = "kv-civic-platform-${local.environment}"
  resource_group_name = azurerm_resource_group.this.name
  location            = local.location
  tenant_id           = data.azurerm_client_config.current.tenant_id
  sku_name            = "Standard"
  purge_protection_enabled    = false
  soft_delete_retention_days  = 7
  tags                = local.tags
}

data "azurerm_client_config" "current" {}

resource "azurerm_key_vault_access_policy" "terraform" {
  key_vault_id = azurerm_key_vault.this.id
  tenant_id    = data.azurerm_client_config.current.tenant_id
  object_id    = data.azurerm_client_config.current.object_id

  secret_permissions = [
    "Get", "List", "Set", "Delete", "Recover", "Backup", "Restore"
  ]
}

# ── Log Analytics ───────────────────────────────────────────────
resource "azurerm_log_analytics_workspace" "this" {
  name                = "log-civic-platform-${local.environment}"
  location            = local.location
  resource_group_name = azurerm_resource_group.this.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = local.tags
}

# ── Networking Module ───────────────────────────────────────────
module "networking" {
  source = "../../modules/networking"

  resource_group_name = azurerm_resource_group.this.name
  location            = local.location
  vnet_name           = "vnet-civic-${local.environment}"
  vnet_address_space  = ["10.0.0.0/16"]

  subnets = {
    system = {
      address_prefixes  = ["10.0.1.0/24"]
      service_endpoints = ["Microsoft.Storage", "Microsoft.KeyVault", "Microsoft.ContainerRegistry"]
    }
    services = {
      address_prefixes  = ["10.0.2.0/23"]
      service_endpoints = ["Microsoft.Storage", "Microsoft.KeyVault"]
    }
    data = {
      address_prefixes  = ["10.0.4.0/23"]
      service_endpoints = ["Microsoft.Storage"]
    }
    edge = {
      address_prefixes  = ["10.0.6.0/24"]
      service_endpoints = []
    }
    AzureFirewallSubnet = {
      address_prefixes  = ["10.0.254.0/26"]
      service_endpoints = []
    }
  }

  firewall_enabled = false
  log_analytics_workspace_id = azurerm_log_analytics_workspace.this.id
  tags = local.tags
}

# ── AKS Module ──────────────────────────────────────────────────
module "aks" {
  source = "../../modules/aks"

  resource_group_name = azurerm_resource_group.this.name
  location            = local.location
  cluster_name        = "aks-civic-${local.environment}"
  kubernetes_version  = "1.29"
  sku_tier            = "Standard"

  vnet_subnet_id = module.networking.subnet_ids["system"]

  system_node_pool = {
    name       = "system"
    vm_size    = "Standard_D4s_v5"
    min_count  = 2
    max_count  = 5
    node_count = 3
    zones      = ["1", "2", "3"]
  }

  user_node_pools = {
    services = {
      vm_size    = "Standard_D8s_v5"
      min_count  = 2
      max_count  = 8
      node_count = 3
      zones      = ["1", "2", "3"]
      node_labels = {
        workload = "services"
      }
    }
    data = {
      vm_size    = "Standard_D4s_v5"
      min_count  = 1
      max_count  = 4
      node_count = 2
      zones      = ["1", "2", "3"]
      node_labels = {
        workload = "data"
      }
    }
  }

  log_analytics_workspace_id = azurerm_log_analytics_workspace.this.id
  identity_ids               = [azurerm_user_assigned_identity.aks.id]
  acr_id                     = azurerm_container_registry.this.id
  key_vault_id               = azurerm_key_vault.this.id

  enable_private_cluster = false
  tags = local.tags
}

# ── Database Module ────────────────────────────────────────────
module "database" {
  source = "../../modules/database"

  resource_group_name = azurerm_resource_group.this.name
  location            = local.location
  environment         = local.environment

  postgresql = {
    enabled     = true
    server_name = "psql-civic-${local.environment}"
    sku_name    = "B_Standard_B1ms"
    storage_mb  = 32768
    db_name     = "civic_platform"
    admin_login = "civic_admin"
    backup_retention_days = 7
    geo_redundant_backup  = false
    version               = "16"
  }

  redis = {
    enabled        = true
    cache_name     = "redis-civic-${local.environment}"
    sku_name       = "Basic"
    family         = "C"
    capacity       = 0
    enable_non_ssl_port = false
    minimum_tls_version = "1.2"
  }

  cosmosdb = {
    enabled         = false
    account_name    = ""
    capabilities    = []
    offer_type      = "Standard"
    consistency_level = "Session"
  }

  subnet_id           = null
  private_dns_zone_ids = module.networking.private_dns_zone_ids
  tags = local.tags
}

# ── Event Hub Module ────────────────────────────────────────────
module "event_hub" {
  source = "../../modules/event-hub"

  resource_group_name = azurerm_resource_group.this.name
  location            = local.location
  environment         = local.environment
  namespace_name      = "evhns-civic-${local.environment}"
  sku                 = "Standard"
  capacity            = 1

  event_hubs = {
    telemetry = {
      partition_count   = 2
      message_retention = 1
      status            = "Active"
      consumer_groups   = ["$Default", "analytics"]
    }
    events = {
      partition_count   = 2
      message_retention = 1
      status            = "Active"
      consumer_groups   = ["$Default"]
    }
    alerts = {
      partition_count   = 1
      message_retention = 7
      status            = "Active"
      consumer_groups   = ["$Default"]
    }
  }

  tags = local.tags
}

# ── Outputs ─────────────────────────────────────────────────────
output "resource_group_name" {
  value = azurerm_resource_group.this.name
}

output "aks_cluster_name" {
  value = module.aks.cluster_name
}

output "acr_name" {
  value = azurerm_container_registry.this.name
}

output "key_vault_name" {
  value = azurerm_key_vault.this.name
}

output "vnet_name" {
  value = module.networking.vnet_name
}

output "subnet_ids" {
  value = module.networking.subnet_ids
}
