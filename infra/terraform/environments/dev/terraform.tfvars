# ── Dev Environment Variables ───────────────────────────────────

environment = "dev"
location    = "eastus2"

# ── AKS ─────────────────────────────────────────────────────────
aks_config = {
  cluster_name   = "aks-civic-dev"
  kubernetes_version = "1.29"
  sku_tier       = "Standard"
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
    }
    data = {
      vm_size    = "Standard_D4s_v5"
      min_count  = 1
      max_count  = 4
      node_count = 2
      zones      = ["1", "2", "3"]
    }
  }
}

# ── Networking ──────────────────────────────────────────────────
networking_config = {
  vnet_address_space = ["10.0.0.0/16"]
  firewall_enabled   = false
}

# ── Database ────────────────────────────────────────────────────
postgresql_config = {
  sku_name   = "B_Standard_B1ms"
  storage_mb = 32768
  backup_retention_days = 7
  geo_redundant_backup  = false
}

redis_config = {
  sku_name = "Basic"
  family   = "C"
  capacity = 0
}

# ── Event Hub ───────────────────────────────────────────────────
eventhub_config = {
  sku      = "Standard"
  capacity = 1
}

# ── Monitoring ──────────────────────────────────────────────────
monitoring_config = {
  log_analytics_retention_days = 30
  prometheus_retention_days   = 15
}
