locals {
  storage_account_name = var.capture_storage_account.name != "" ? var.capture_storage_account.name : "${replace(var.namespace_name, "-", "")}capture"
}

# ── Event Hubs Namespace ────────────────────────────────────────
resource "azurerm_eventhub_namespace" "this" {
  name                 = var.namespace_name
  location             = var.location
  resource_group_name  = var.resource_group_name
  sku                  = var.sku
  capacity             = var.capacity
  auto_inflate_enabled = var.auto_inflate_enabled
  maximum_throughput_units = var.auto_inflate_enabled ? var.maximum_throughput_units : null
  zone_redundant       = var.sku == "Premium" ? true : false
  tags                 = var.tags
}

# ── Event Hubs ──────────────────────────────────────────────────
resource "azurerm_eventhub" "this" {
  for_each = var.event_hubs

  name                = each.key
  namespace_name      = azurerm_eventhub_namespace.this.name
  resource_group_name = var.resource_group_name
  partition_count     = each.value.partition_count
  message_retention   = each.value.message_retention
  status              = each.value.status
}

# ── Consumer Groups ─────────────────────────────────────────────
resource "azurerm_eventhub_consumer_group" "this" {
  for_each = {
    for pair in flatten([
      for hub_name, hub in var.event_hubs : [
        for group in try(hub.consumer_groups, ["$Default"]) : {
          key  = "${hub_name}-${group}"
          hub  = hub_name
          group = group
        }
      ]
    ]) : pair.key => pair
  }

  name                = each.value.group
  namespace_name      = azurerm_eventhub_namespace.this.name
  eventhub_name       = azurerm_eventhub.this[each.value.hub].name
  resource_group_name = var.resource_group_name
}

# ── Storage Account for Capture ─────────────────────────────────
resource "azurerm_storage_account" "capture" {
  count = anytrue([for hub in var.event_hubs : hub.capture_enabled]) ? 1 : 0

  name                     = local.storage_account_name
  resource_group_name      = var.resource_group_name
  location                 = var.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  blob_public_access_allowed = false
  minimum_tls_version       = "TLS1_2"
  tags                     = var.tags
}

resource "azurerm_storage_container" "capture" {
  count = anytrue([for hub in var.event_hubs : hub.capture_enabled]) ? 1 : 0

  name                  = var.capture_storage_account.container_name
  storage_account_name  = azurerm_storage_account.capture[0].name
  container_access_type = "private"
}

# ── Capture Descriptions ────────────────────────────────────────
resource "azurerm_eventhub_namespace_schema_group" "capture" {
  for_each = {
    for hub_name, hub in var.event_hubs : hub_name => hub
    if hub.capture_enabled
  }

  name                 = "${each.key}-capture-schema"
  namespace_id         = azurerm_eventhub_namespace.this.id
  schema_compatibility = "Forward"
  schema_type          = "Avro"
}

# ── Authorization Rules ─────────────────────────────────────────
resource "azurerm_eventhub_authorization_rule" "ingest" {
  name                = "ingest"
  namespace_name      = azurerm_eventhub_namespace.this.name
  eventhub_name       = azurerm_eventhub.this["telemetry"].name
  resource_group_name = var.resource_group_name
  listen              = true
  send                = true
  manage              = false
}

resource "azurerm_eventhub_authorization_rule" "process" {
  name                = "process"
  namespace_name      = azurerm_eventhub_namespace.this.name
  eventhub_name       = azurerm_eventhub.this["events"].name
  resource_group_name = var.resource_group_name
  listen              = true
  send                = false
  manage              = false
}

resource "azurerm_eventhub_authorization_rule" "alerts" {
  name                = "alerts"
  namespace_name      = azurerm_eventhub_namespace.this.name
  eventhub_name       = azurerm_eventhub.this["alerts"].name
  resource_group_name = var.resource_group_name
  listen              = true
  send                = false
  manage              = false
}

# ── Private Endpoint ────────────────────────────────────────────
resource "azurerm_private_endpoint" "eventhub" {
  count               = var.subnet_id != null ? 1 : 0
  name                = "pe-${var.namespace_name}"
  location            = var.location
  resource_group_name = var.resource_group_name
  subnet_id           = var.subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = "psc-${var.namespace_name}"
    private_connection_resource_id = azurerm_eventhub_namespace.this.id
    subresource_names              = ["namespace"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "eventhub-dns-zone-group"
    private_dns_zone_ids = var.private_dns_zone_id != null ? [var.private_dns_zone_id] : []
  }
}

# ── Outputs ─────────────────────────────────────────────────────
output "namespace_id" {
  value = azurerm_eventhub_namespace.this.id
}

output "namespace_name" {
  value = azurerm_eventhub_namespace.this.name
}

output "event_hub_ids" {
  value = {
    for k, hub in azurerm_eventhub.this : k => hub.id
  }
}

output "event_hub_names" {
  value = {
    for k, hub in azurerm_eventhub.this : k => hub.name
  }
}

output "ingest_connection_string" {
  value     = azurerm_eventhub_authorization_rule.ingest.primary_connection_string
  sensitive = true
}

output "process_connection_string" {
  value     = azurerm_eventhub_authorization_rule.process.primary_connection_string
  sensitive = true
}

output "capture_storage_account_name" {
  value = try(azurerm_storage_account.capture[0].name, null)
}
