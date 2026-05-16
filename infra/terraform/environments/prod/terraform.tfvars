# ── Production Environment Variables ─────────────────────────────

environment = "prod"
primary_location   = "eastus"
dr_location        = "westus"

# ── AKS ─────────────────────────────────────────────────────────
aks_config = {
  cluster_name   = "aks-civic-prod"
  kubernetes_version = "1.29"
  sku_tier       = "Standard"

  system_node_pool = {
    name       = "system"
    vm_size    = "Standard_D8s_v5"
    min_count  = 3
    max_count  = 10
    node_count = 5
    zones      = ["1", "2", "3"]
  }

  user_node_pools = {
    services = {
      vm_size    = "Standard_D16s_v5"
      min_count  = 5
      max_count  = 30
      node_count = 10
      zones      = ["1", "2", "3"]
    }
    data = {
      vm_size    = "Standard_D8s_v5"
      min_count  = 3
      max_count  = 15
      node_count = 5
      zones      = ["1", "2", "3"]
    }
    gpu = {
      vm_size    = "Standard_NC12s_v3"
      min_count  = 2
      max_count  = 10
      node_count = 3
      zones      = ["1", "2", "3"]
    }
    spot = {
      vm_size    = "Standard_D8s_v5"
      min_count  = 0
      max_count  = 10
      node_count = 0
      zones      = ["1", "2", "3"]
    }
  }

  enable_private_cluster = true
  auto_upgrade_channel   = "stable"
}

# ── Networking ──────────────────────────────────────────────────
networking_config = {
  vnet_address_space = ["10.0.0.0/16"]
  firewall_enabled   = true
  firewall_sku_tier  = "Premium"
}

# ── Database ────────────────────────────────────────────────────
postgresql_config = {
  sku_name   = "GP_Standard_D4s_v3"
  storage_mb = 524288
  backup_retention_days = 35
  geo_redundant_backup  = true
  high_availability_mode = "ZoneRedundant"
}

redis_config = {
  sku_name       = "Premium"
  family         = "P"
  capacity       = 2
  shard_count    = 3
}

cosmosdb_config = {
  enabled = true
  capabilities = ["EnableServerless"]
  failover_location = "westus"
}

# ── Event Hub ───────────────────────────────────────────────────
eventhub_config = {
  sku      = "Premium"
  capacity = 4
  auto_inflate_max_throughput = 20
}

# ── Monitoring ──────────────────────────────────────────────────
monitoring_config = {
  log_analytics_retention_days = 365
  prometheus_retention_days   = 90
  grafana_enabled             = true
  loki_enabled               = true
}
