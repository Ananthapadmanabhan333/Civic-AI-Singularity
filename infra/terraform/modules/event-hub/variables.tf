variable "resource_group_name" {
  description = "Resource group name"
  type        = string
}

variable "location" {
  description = "Azure region"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "namespace_name" {
  description = "Event Hubs namespace name"
  type        = string
}

variable "sku" {
  description = "SKU for Event Hubs (Basic, Standard, Premium)"
  type        = string
  default     = "Standard"
}

variable "capacity" {
  description = "Throughput units / processing units"
  type        = number
  default     = 1
}

variable "maximum_throughput_units" {
  description = "Maximum throughput units (auto-inflate)"
  type        = number
  default     = 4
}

variable "auto_inflate_enabled" {
  description = "Enable auto-inflate"
  type        = bool
  default     = true
}

variable "event_hubs" {
  description = "Event Hub instances configuration"
  type = map(object({
    partition_count   = number
    message_retention = number
    status            = string
    consumer_groups   = optional(list(string), ["$Default"])
    capture_enabled   = optional(bool, false)
    capture_interval  = optional(number, 300)
    capture_size_limit = optional(number, 314572800)
    capture_format    = optional(string, "Avro")
  }))
  default = {
    telemetry = {
      partition_count   = 4
      message_retention = 7
      status            = "Active"
      consumer_groups   = ["$Default", "analytics", "digital-twin", "monitoring"]
      capture_enabled   = true
    }
    events = {
      partition_count   = 4
      message_retention = 7
      status            = "Active"
      consumer_groups   = ["$Default", "governance", "emergency"]
    }
    alerts = {
      partition_count   = 2
      message_retention = 30
      status            = "Active"
      consumer_groups   = ["$Default", "emergency-response", "notification"]
      capture_enabled   = true
    }
  }
}

variable "capture_storage_account" {
  description = "Storage account for Event Hubs Capture"
  type = object({
    name          = string
    container_name = string
  })
  default = {
    name          = ""
    container_name = "eventhub-capture"
  }
}

variable "subnet_id" {
  description = "Subnet ID for private endpoint"
  type        = string
  default     = null
}

variable "private_dns_zone_id" {
  description = "Private DNS zone ID"
  type        = string
  default     = null
}

variable "tags" {
  description = "Tags for resources"
  type        = map(string)
  default     = {}
}
