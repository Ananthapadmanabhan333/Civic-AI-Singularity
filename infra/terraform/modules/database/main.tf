locals {
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}

# ── PostgreSQL Flexible Server ──────────────────────────────────
resource "random_password" "postgresql_admin" {
  count  = var.postgresql.enabled ? 1 : 0
  length = 32
  special = false
}

resource "azurerm_postgresql_flexible_server" "this" {
  count                = var.postgresql.enabled ? 1 : 0
  name                 = var.postgresql.server_name
  resource_group_name  = local.resource_group_name
  location             = local.location
  version              = var.postgresql.version
  administrator_login  = var.postgresql.admin_login
  administrator_password = random_password.postgresql_admin[0].result
  zone                 = try(var.postgresql.zone, null)
  sku_name             = var.postgresql.sku_name
  storage_mb           = var.postgresql.storage_mb
  backup_retention_days = var.postgresql.backup_retention_days
  geo_redundant_backup_enabled = var.postgresql.geo_redundant_backup
  create_mode               = "Default"
  public_network_access_enabled = false

  dynamic "high_availability" {
    for_each = try(var.postgresql.high_availability, null) != null ? [var.postgresql.high_availability] : []
    content {
      mode = high_availability.value.mode
    }
  }

  dynamic "identity" {
    for_each = try(var.postgresql.high_availability, null) != null ? [1] : []
    content {
      type = "SystemAssigned"
    }
  }

  tags = local.tags
}

resource "azurerm_postgresql_flexible_server_database" "this" {
  count     = var.postgresql.enabled ? 1 : 0
  name      = var.postgresql.db_name
  server_id = azurerm_postgresql_flexible_server.this[0].id
  collation = "en_US.UTF8"
  charset   = "UTF8"
}

resource "azurerm_private_endpoint" "postgresql" {
  count               = var.postgresql.enabled && var.subnet_id != null ? 1 : 0
  name                = "pe-${var.postgresql.server_name}"
  location            = local.location
  resource_group_name = local.resource_group_name
  subnet_id           = var.subnet_id
  tags                = local.tags

  private_service_connection {
    name                           = "psc-${var.postgresql.server_name}"
    private_connection_resource_id = azurerm_postgresql_flexible_server.this[0].id
    subresource_names              = ["postgresqlServer"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "postgres-dns-zone-group"
    private_dns_zone_ids = [var.private_dns_zone_ids["postgres"]]
  }
}

# ── Azure Redis Cache ──────────────────────────────────────────
resource "azurerm_redis_cache" "this" {
  count               = var.redis.enabled ? 1 : 0
  name                = var.redis.cache_name
  location            = local.location
  resource_group_name = local.resource_group_name
  capacity            = var.redis.capacity
  family              = var.redis.family
  sku_name            = var.redis.sku_name
  enable_non_ssl_port = var.redis.enable_non_ssl_port
  minimum_tls_version = var.redis.minimum_tls_version
  shard_count         = try(var.redis.shard_count, null)
  subnet_id           = try(var.redis.subnet_id, null)
  public_network_access_enabled = var.redis.subnet_id == null ? true : false
  redis_configuration {
    maxmemory_policy      = try(var.redis.redis_configuration.maxmemory_policy, "allkeys-lru")
    maxmemory_reserved    = try(var.redis.redis_configuration.maxmemory_reserved, null)
    maxfragmentationmemory_reserved = try(var.redis.redis_configuration.maxfragmentationmemory_reserved, null)
  }
  dynamic "patch_schedule" {
    for_each = try(var.redis.patch_schedule, [])
    content {
      day_of_week    = patch_schedule.value.day_of_week
      start_hour_utc = patch_schedule.value.start_hour_utc
    }
  }
  tags = local.tags
}

resource "azurerm_redis_firewall_rule" "allow_subnet" {
  count = var.redis.enabled && var.subnet_id != null ? 1 : 0
  name  = "AllowSubnet"
  redis_cache_name = azurerm_redis_cache.this[0].name
  resource_group_name = local.resource_group_name
  start_ip  = cidrhost(data.azurerm_subnet.redis_subnet[0].address_prefix, 0)
  end_ip    = cidrhost(data.azurerm_subnet.redis_subnet[0].address_prefix, -1)
}

data "azurerm_subnet" "redis_subnet" {
  count                = var.redis.enabled && var.subnet_id != null ? 1 : 0
  name                 = split("/", var.subnet_id)[length(split("/", var.subnet_id)) - 1]
  resource_group_name  = split("/", var.subnet_id)[4]
  virtual_network_name = split("/", var.subnet_id)[8]
}

# ── Cosmos DB ───────────────────────────────────────────────────
resource "azurerm_cosmosdb_account" "this" {
  count               = var.cosmosdb.enabled ? 1 : 0
  name                = var.cosmosdb.account_name
  location            = local.location
  resource_group_name = local.resource_group_name
  offer_type          = var.cosmosdb.offer_type
  kind                = "GlobalDocumentDB"
  capabilities        = var.cosmosdb.capabilities
  enable_free_tier    = var.cosmosdb.enable_free_tier

  consistency_policy {
    consistency_level       = var.cosmosdb.consistency_level
    max_interval_in_seconds = 5
    max_staleness_prefix    = 100
  }

  dynamic "geo_location" {
    for_each = var.cosmosdb.failover_location != null ? [var.cosmosdb.failover_location] : []
    content {
      location          = geo_location.value
      failover_priority = 1
    }
  }

  geo_location {
    location          = local.location
    failover_priority = 0
  }

  tags = local.tags
}

# ── Secrets ─────────────────────────────────────────────────────
resource "azurerm_key_vault_secret" "postgresql_password" {
  count        = var.postgresql.enabled ? 1 : 0
  name         = "postgresql-password"
  value        = random_password.postgresql_admin[0].result
  key_vault_id = data.azurerm_key_vault.platform[0].id
}

data "azurerm_key_vault" "platform" {
  count               = var.postgresql.enabled ? 1 : 0
  name                = "kv-civic-platform-${var.environment}"
  resource_group_name = local.resource_group_name
}

# ── Outputs ─────────────────────────────────────────────────────
output "postgresql_server_id" {
  value = try(azurerm_postgresql_flexible_server.this[0].id, null)
}

output "postgresql_server_fqdn" {
  value = try(azurerm_postgresql_flexible_server.this[0].fqdn, null)
}

output "postgresql_database_name" {
  value = try(azurerm_postgresql_flexible_server_database.this[0].name, null)
}

output "redis_cache_id" {
  value = try(azurerm_redis_cache.this[0].id, null)
}

output "redis_hostname" {
  value = try(azurerm_redis_cache.this[0].hostname, null)
}

output "redis_ssl_port" {
  value = try(azurerm_redis_cache.this[0].ssl_port, null)
}

output "redis_primary_access_key" {
  value     = try(azurerm_redis_cache.this[0].primary_access_key, null)
  sensitive = true
}

output "cosmosdb_account_id" {
  value = try(azurerm_cosmosdb_account.this[0].id, null)
}

output "cosmosdb_endpoint" {
  value = try(azurerm_cosmosdb_account.this[0].endpoint, null)
}

output "cosmosdb_primary_key" {
  value     = try(azurerm_cosmosdb_account.this[0].primary_key, null)
  sensitive = true
}
