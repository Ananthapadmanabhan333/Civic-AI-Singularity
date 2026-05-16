resource "azurerm_kubernetes_cluster" "this" {
  name                = var.cluster_name
  location            = var.location
  resource_group_name = var.resource_group_name
  dns_prefix          = replace(var.cluster_name, "/[^a-z0-9-]/", "")
  kubernetes_version  = var.kubernetes_version
  sku_tier            = var.sku_tier
  node_resource_group = "${var.resource_group_name}-aks-nodes"

  default_node_pool {
    name                = var.system_node_pool.name
    vm_size             = var.system_node_pool.vm_size
    zones               = var.system_node_pool.zones
    enable_auto_scaling = true
    min_count           = var.system_node_pool.min_count
    max_count           = var.system_node_pool.max_count
    node_count          = try(var.system_node_pool.node_count, null)
    vnet_subnet_id      = var.vnet_subnet_id
    orchestrator_version = var.kubernetes_version
    node_labels = {
      "node.kubernetes.io/role" = "system"
    }
  }

  identity {
    type         = "UserAssigned"
    identity_ids = var.identity_ids
  }

  network_profile {
    network_plugin     = var.network_plugin
    network_policy     = var.network_policy
    pod_cidr           = var.pod_cidr
    service_cidr       = var.service_cidr
    dns_service_ip     = var.dns_service_ip
    outbound_type      = "loadBalancer"
    load_balancer_sku  = "standard"
  }

  dynamic "azure_active_directory_role_based_access_control" {
    for_each = var.oidc_issuer_enabled ? [1] : []
    content {
      managed            = true
      azure_rbac_enabled = true
    }
  }

  oidc_issuer_enabled       = var.oidc_issuer_enabled
  workload_identity_enabled = var.workload_identity_enabled
  open_service_mesh_enabled = false
  http_application_routing_enabled = false

  storage_profile {
    blob_driver_enabled = true
    disk_driver_enabled = true
    file_driver_enabled = true
  }

  dynamic "ingress_application_gateway" {
    for_each = var.ingress_application_gateway_enabled ? [1] : []
    content {
      enabled = true
    }
  }

  dynamic "key_vault_secrets_provider" {
    for_each = var.key_vault_id != null ? [1] : []
    content {
      secret_rotation_enabled = true
    }
  }

  dynamic "azure_policy" {
    for_each = var.azure_policy_enabled ? [1] : []
    content {
      enabled = true
    }
  }

  dynamic "maintenance_window" {
    for_each = var.auto_upgrade_channel != "none" ? [1] : []
    content {
      allowed {
        day   = var.maintenance_window.day_of_week
        hours = [var.maintenance_window.start_hour]
      }
    }
  }

  auto_upgrade_channel        = var.auto_upgrade_channel
  node_os_channel_upgrade     = var.node_os_channel_upgrade
  local_account_disabled      = false

  dynamic "microsoft_defender" {
    for_each = var.log_analytics_workspace_id != null ? [1] : []
    content {
      log_analytics_workspace_id = var.log_analytics_workspace_id
    }
  }

  dynamic "oms_agent" {
    for_each = var.log_analytics_workspace_id != null ? [1] : []
    content {
      log_analytics_workspace_id = var.log_analytics_workspace_id
    }
  }

  private_cluster_enabled           = var.enable_private_cluster
  dynamic "private_cluster_public_fqdn_enabled" {
    for_each = var.enable_private_cluster ? [1] : []
    content {
      enabled = false
    }
  }

  dynamic "api_server_access_profile" {
    for_each = var.enable_private_cluster ? [1] : []
    content {
      authorized_ip_ranges = var.enable_private_cluster ? [] : null
    }
  }

  tags = var.tags

  lifecycle {
    ignore_changes = [
      default_node_pool[0].node_count,
      kubernetes_version,
    ]
  }
}

# ── User Node Pools ─────────────────────────────────────────────
resource "azurerm_kubernetes_cluster_node_pool" "user" {
  for_each = var.user_node_pools

  name                  = each.key
  kubernetes_cluster_id = azurerm_kubernetes_cluster.this.id
  vm_size               = each.value.vm_size
  zones                 = each.value.zones
  enable_auto_scaling   = true
  min_count             = each.value.min_count
  max_count             = each.value.max_count
  node_count            = try(each.value.node_count, null)
  vnet_subnet_id        = var.vnet_subnet_id
  orchestrator_version  = var.kubernetes_version
  node_taints           = try(each.value.node_taints, [])
  node_labels           = try(each.value.node_labels, {})
  os_type               = try(each.value.os_type, "Linux")
  priority              = try(each.value.enable_spot, false) ? "Spot" : "Regular"
  spot_max_price        = try(each.value.enable_spot, false) ? -1 : null

  tags = var.tags

  lifecycle {
    ignore_changes = [
      node_count,
    ]
  }
}

# ── RBAC: ACR Pull ──────────────────────────────────────────────
resource "azurerm_role_assignment" "acr_pull" {
  count                = var.acr_id != null ? 1 : 0
  scope                = var.acr_id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_kubernetes_cluster.this.kubelet_identity[0].object_id
}

# ── RBAC: Key Vault Secrets ─────────────────────────────────────
resource "azurerm_role_assignment" "key_vault" {
  count                = var.key_vault_id != null ? 1 : 0
  scope                = var.key_vault_id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_kubernetes_cluster.this.kubelet_identity[0].object_id
}

# ── Outputs ─────────────────────────────────────────────────────
output "cluster_id" {
  value = azurerm_kubernetes_cluster.this.id
}

output "cluster_name" {
  value = azurerm_kubernetes_cluster.this.name
}

output "cluster_fqdn" {
  value = azurerm_kubernetes_cluster.this.fqdn
}

output "cluster_private_fqdn" {
  value = azurerm_kubernetes_cluster.this.private_fqdn
}

output "kube_config_raw" {
  value     = azurerm_kubernetes_cluster.this.kube_config_raw
  sensitive = true
}

output "kubelet_identity" {
  value = azurerm_kubernetes_cluster.this.kubelet_identity
}

output "oidc_issuer_url" {
  value = azurerm_kubernetes_cluster.this.oidc_issuer_url
}

output "node_resource_group" {
  value = azurerm_kubernetes_cluster.this.node_resource_group
}
