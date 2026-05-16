variable "resource_group_name" {
  description = "Resource group name for AKS"
  type        = string
}

variable "location" {
  description = "Azure region"
  type        = string
}

variable "cluster_name" {
  description = "AKS cluster name"
  type        = string
}

variable "kubernetes_version" {
  description = "Kubernetes version"
  type        = string
  default     = "1.29"
}

variable "sku_tier" {
  description = "AKS SKU tier (Free, Standard, Premium)"
  type        = string
  default     = "Standard"
}

variable "system_node_pool" {
  description = "System node pool configuration"
  type = object({
    name       = string
    vm_size    = string
    min_count  = number
    max_count  = number
    node_count = optional(number)
    zones      = list(string)
  })
  default = {
    name       = "system"
    vm_size    = "Standard_D4s_v5"
    min_count  = 2
    max_count  = 5
    node_count = 3
    zones      = ["1", "2", "3"]
  }
}

variable "user_node_pools" {
  description = "User node pools configuration"
  type = map(object({
    vm_size         = string
    min_count       = number
    max_count       = number
    node_count      = optional(number)
    zones           = list(string)
    node_taints     = optional(list(string))
    node_labels     = optional(map(string))
    enable_gpu      = optional(bool, false)
    enable_spot     = optional(bool, false)
    os_type         = optional(string, "Linux")
  }))
  default = {
    services = {
      vm_size    = "Standard_D8s_v5"
      min_count  = 3
      max_count  = 15
      node_count = 5
      zones      = ["1", "2", "3"]
      node_labels = {
        workload = "services"
      }
    }
    data = {
      vm_size    = "Standard_D4s_v5"
      min_count  = 2
      max_count  = 8
      node_count = 3
      zones      = ["1", "2", "3"]
      node_labels = {
        workload = "data"
      }
    }
    gpu = {
      vm_size    = "Standard_NC6s_v3"
      min_count  = 0
      max_count  = 5
      node_count = 1
      zones      = ["1", "2", "3"]
      enable_gpu = true
      node_labels = {
        workload = "gpu"
      }
      node_taints = ["sku=gpu:NoSchedule"]
    }
  }
}

variable "network_plugin" {
  description = "Network plugin for AKS"
  type        = string
  default     = "azure"
}

variable "network_policy" {
  description = "Network policy for AKS (calico or azure)"
  type        = string
  default     = "calico"
}

variable "vnet_subnet_id" {
  description = "Subnet ID for AKS cluster"
  type        = string
}

variable "pod_cidr" {
  description = "CIDR for pods"
  type        = string
  default     = "10.244.0.0/16"
}

variable "service_cidr" {
  description = "CIDR for services"
  type        = string
  default     = "10.245.0.0/16"
}

variable "dns_service_ip" {
  description = "DNS service IP"
  type        = string
  default     = "10.245.0.10"
}

variable "log_analytics_workspace_id" {
  description = "Log Analytics Workspace ID"
  type        = string
  default     = null
}

variable "tags" {
  description = "Tags for resources"
  type        = map(string)
  default     = {}
}

variable "enable_private_cluster" {
  description = "Enable private cluster"
  type        = bool
  default     = false
}

variable "private_dns_zone_id" {
  description = "Private DNS zone ID for private cluster"
  type        = string
  default     = null
}

variable "identity_ids" {
  description = "User-assigned managed identity IDs"
  type        = list(string)
  default     = []
}

variable "acr_id" {
  description = "Azure Container Registry ID for RBAC"
  type        = string
  default     = null
}

variable "key_vault_id" {
  description = "Key Vault ID for CSI driver"
  type        = string
  default     = null
}

variable "azure_policy_enabled" {
  description = "Enable Azure Policy add-on"
  type        = bool
  default     = true
}

variable "ingress_application_gateway_enabled" {
  description = "Enable Application Gateway Ingress Controller"
  type        = bool
  default     = false
}

variable "oidc_issuer_enabled" {
  description = "Enable OIDC issuer"
  type        = bool
  default     = true
}

variable "workload_identity_enabled" {
  description = "Enable workload identity"
  type        = bool
  default     = true
}

variable "maintenance_window" {
  description = "Maintenance window configuration"
  type = object({
    day_of_week   = string
    start_hour    = number
    start_minute  = number
    duration_hours = number
  })
  default = {
    day_of_week    = "Sunday"
    start_hour     = 2
    start_minute   = 0
    duration_hours = 4
  }
}

variable "auto_upgrade_channel" {
  description = "Auto-upgrade channel (none, patch, rapid, stable)"
  type        = string
  default     = "stable"
}

variable "node_os_channel_upgrade" {
  description = "Node OS channel upgrade (None, Unmanaged, NodeImage, SecurityPatch)"
  type        = string
  default     = "NodeImage"
}
