variable "resource_group_name" {
  description = "Resource group name"
  type        = string
}

variable "location" {
  description = "Azure region"
  type        = string
}

variable "vnet_name" {
  description = "Virtual Network name"
  type        = string
}

variable "vnet_address_space" {
  description = "Address space for VNet"
  type        = list(string)
}

variable "subnets" {
  description = "Subnet configuration"
  type = map(object({
    address_prefixes  = list(string)
    service_endpoints = optional(list(string), [])
    delegation        = optional(string)
    private_endpoint_network_policies_enabled = optional(bool, true)
  }))
}

variable "firewall_enabled" {
  description = "Enable Azure Firewall"
  type        = bool
  default     = true
}

variable "firewall_sku_tier" {
  description = "Azure Firewall SKU tier (Standard or Premium)"
  type        = string
  default     = "Standard"
}

variable "private_dns_zones" {
  description = "Private DNS zones to create"
  type = map(object({
    name                = string
    registration_enabled = optional(bool, false)
    vnet_link_enabled   = optional(bool, true)
  }))
  default = {
    postgres = {
      name = "privatelink.postgres.database.azure.com"
    }
    redis = {
      name = "privatelink.redis.cache.windows.net"
    }
    eventhub = {
      name = "privatelink.servicebus.windows.net"
    }
    blob = {
      name = "privatelink.blob.core.windows.net"
    }
  }
}

variable "log_analytics_workspace_id" {
  description = "Log Analytics Workspace ID for firewall diagnostics"
  type        = string
  default     = null
}

variable "tags" {
  description = "Tags for resources"
  type        = map(string)
  default     = {}
}
