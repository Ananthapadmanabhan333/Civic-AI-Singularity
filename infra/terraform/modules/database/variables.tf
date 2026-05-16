variable "resource_group_name" {
  description = "Resource group name"
  type        = string
}

variable "location" {
  description = "Azure region"
  type        = string
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
}

variable "postgresql" {
  description = "PostgreSQL Flexible Server configuration"
  type = object({
    enabled       = bool
    server_name   = string
    sku_name      = string
    storage_mb    = number
    db_name       = string
    admin_login   = string
    backup_retention_days = number
    geo_redundant_backup  = bool
    high_availability = optional(object({
      mode = string
    }))
    zone                      = optional(string)
    delegated_subnet_id       = optional(string)
    private_dns_zone_id       = optional(string)
    version                   = optional(string, "16")
  })
}

variable "redis" {
  description = "Redis Cache configuration"
  type = object({
    enabled     = bool
    cache_name  = string
    sku_name    = string
    family      = string
    capacity    = number
    shard_count = optional(number)
    enable_non_ssl_port = bool
    minimum_tls_version = string
    subnet_id           = optional(string)
    private_dns_zone_id = optional(string)
    redis_configuration = optional(map(string), {})
    patch_schedule = optional(list(object({
      day_of_week    = string
      start_hour_utc = number
    })))
  })
}

variable "cosmosdb" {
  description = "CosmosDB configuration (optional)"
  type = object({
    enabled        = bool
    account_name   = string
    capabilities   = list(string)
    offer_type     = string
    consistency_level = string
    failover_location = optional(string)
    enable_free_tier  = optional(bool, false)
    enable_analytical_storage = optional(bool, false)
    subnet_id           = optional(string)
    private_dns_zone_id = optional(string)
  })
  default = {
    enabled        = false
    account_name   = ""
    capabilities   = ["EnableServerless"]
    offer_type     = "Standard"
    consistency_level = "Session"
  }
}

variable "subnet_id" {
  description = "Subnet ID for private endpoints"
  type        = string
  default     = null
}

variable "private_dns_zone_ids" {
  description = "Private DNS zone IDs"
  type        = map(string)
  default     = {}
}

variable "tags" {
  description = "Tags for resources"
  type        = map(string)
  default     = {}
}
