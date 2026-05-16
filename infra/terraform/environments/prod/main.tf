locals {
  environment = "prod"
  primary_location   = "eastus"
  dr_location        = "westus"
  tags = {
    environment = local.environment
    managed-by  = "terraform"
    project     = "civic-ai"
    cost-center = "production"
    criticality = "high"
  }
}

# ── Data Sources ────────────────────────────────────────────────
data "azurerm_client_config" "current" {}

# ── Primary Region ──────────────────────────────────────────────

## Resource Group
resource "azurerm_resource_group" "primary" {
  name     = "rg-civic-platform-${local.environment}"
  location = local.primary_location
  tags     = local.tags
}

## Managed Identity
resource "azurerm_user_assigned_identity" "aks_primary" {
  name                = "id-civic-aks-${local.environment}"
  resource_group_name = azurerm_resource_group.primary.name
  location            = local.primary_location
  tags                = local.tags
}

## Azure Container Registry
resource "azurerm_container_registry" "primary" {
  name                = "civicacr${local.environment}"
  resource_group_name = azurerm_resource_group.primary.name
  location            = local.primary_location
  sku                 = "Premium"
  admin_enabled       = false
  geo_replications {
    location = local.dr_location
  }
  network_rule_set {
    default_action = "Deny"
  }
  tags = local.tags
}

## Key Vault
resource "azurerm_key_vault" "primary" {
  name                = "kv-civic-platform-${local.environment}"
  resource_group_name = azurerm_resource_group.primary.name
  location            = local.primary_location
  tenant_id           = data.azurerm_client_config.current.tenant_id
  sku_name            = "Premium"
  purge_protection_enabled    = true
  soft_delete_retention_days  = 90
  enabled_for_disk_encryption = true
  enable_rbac_authorization   = true
  tags = local.tags
}

## Log Analytics
resource "azurerm_log_analytics_workspace" "primary" {
  name                = "log-civic-platform-${local.environment}"
  location            = local.primary_location
  resource_group_name = azurerm_resource_group.primary.name
  sku                 = "PerGB2018"
  retention_in_days   = 365
  tags                = local.tags
}

## Networking
module "networking_primary" {
  source = "../../modules/networking"

  resource_group_name = azurerm_resource_group.primary.name
  location            = local.primary_location
  vnet_name           = "vnet-civic-${local.environment}"
  vnet_address_space  = ["10.0.0.0/16"]

  subnets = {
    system = {
      address_prefixes  = ["10.0.1.0/24"]
      service_endpoints = ["Microsoft.Storage", "Microsoft.KeyVault", "Microsoft.ContainerRegistry", "Microsoft.Sql"]
    }
    services = {
      address_prefixes  = ["10.0.2.0/22"]
      service_endpoints = ["Microsoft.Storage", "Microsoft.KeyVault", "Microsoft.Sql"]
    }
    data = {
      address_prefixes  = ["10.0.6.0/23"]
      service_endpoints = ["Microsoft.Storage"]
    }
    edge = {
      address_prefixes  = ["10.0.8.0/24"]
      service_endpoints = []
    }
    AzureFirewallSubnet = {
      address_prefixes  = ["10.0.254.0/26"]
      service_endpoints = []
    }
  }

  firewall_enabled = true
  firewall_sku_tier = "Premium"
  log_analytics_workspace_id = azurerm_log_analytics_workspace.primary.id
  tags = local.tags
}

## AKS
module "aks_primary" {
  source = "../../modules/aks"

  resource_group_name = azurerm_resource_group.primary.name
  location            = local.primary_location
  cluster_name        = "aks-civic-${local.environment}"
  kubernetes_version  = "1.29"
  sku_tier            = "Standard"

  vnet_subnet_id = module.networking_primary.subnet_ids["system"]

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
      node_labels = {
        workload = "services"
      }
    }
    data = {
      vm_size    = "Standard_D8s_v5"
      min_count  = 3
      max_count  = 15
      node_count = 5
      zones      = ["1", "2", "3"]
      node_labels = {
        workload = "data"
      }
    }
    gpu = {
      vm_size    = "Standard_NC12s_v3"
      min_count  = 2
      max_count  = 10
      node_count = 3
      zones      = ["1", "2", "3"]
      enable_gpu = true
      node_labels = {
        workload = "gpu"
      }
      node_taints = ["sku=gpu:NoSchedule"]
    }
    spot = {
      vm_size    = "Standard_D8s_v5"
      min_count  = 0
      max_count  = 10
      node_count = 0
      zones      = ["1", "2", "3"]
      enable_spot = true
      node_labels = {
        workload = "spot"
      }
      node_taints = ["kubernetes.azure.com/scalesetpriority=spot:NoSchedule"]
    }
  }

  log_analytics_workspace_id = azurerm_log_analytics_workspace.primary.id
  identity_ids               = [azurerm_user_assigned_identity.aks_primary.id]
  acr_id                     = azurerm_container_registry.primary.id
  key_vault_id               = azurerm_key_vault.primary.id

  enable_private_cluster = true
  oidc_issuer_enabled    = true
  workload_identity_enabled = true
  auto_upgrade_channel   = "stable"
  tags = local.tags
}

## Database (Primary)
module "database_primary" {
  source = "../../modules/database"

  resource_group_name = azurerm_resource_group.primary.name
  location            = local.primary_location
  environment         = local.environment

  postgresql = {
    enabled     = true
    server_name = "psql-civic-${local.environment}"
    sku_name    = "GP_Standard_D4s_v3"
    storage_mb  = 524288
    db_name     = "civic_platform"
    admin_login = "civic_admin"
    backup_retention_days = 35
    geo_redundant_backup  = true
    version               = "16"
    high_availability = {
      mode = "ZoneRedundant"
    }
    zone = null
    delegated_subnet_id = module.networking_primary.subnet_ids["data"]
    private_dns_zone_id = module.networking_primary.private_dns_zone_ids["postgres"]
  }

  redis = {
    enabled        = true
    cache_name     = "redis-civic-${local.environment}"
    sku_name       = "Premium"
    family         = "P"
    capacity       = 2
    shard_count    = 3
    enable_non_ssl_port = false
    minimum_tls_version = "1.2"
    subnet_id           = module.networking_primary.subnet_ids["data"]
    private_dns_zone_id = module.networking_primary.private_dns_zone_ids["redis"]
    redis_configuration = {
      maxmemory_policy     = "allkeys-lru"
      maxmemory_reserved   = "500"
      maxfragmentationmemory_reserved = "500"
    }
    patch_schedule = [
      {
        day_of_week    = "Sunday"
        start_hour_utc = 2
      }
    ]
  }

  cosmosdb = {
    enabled        = true
    account_name   = "cosmos-civic-${local.environment}"
    capabilities   = ["EnableServerless"]
    offer_type     = "Standard"
    consistency_level = "Session"
    failover_location  = local.dr_location
    enable_free_tier   = false
    enable_analytical_storage = true
    subnet_id           = module.networking_primary.subnet_ids["data"]
    private_dns_zone_id = module.networking_primary.private_dns_zone_ids["cosmos"]
  }

  subnet_id           = module.networking_primary.subnet_ids["data"]
  private_dns_zone_ids = module.networking_primary.private_dns_zone_ids
  tags = local.tags
}

## Event Hub (Primary)
module "event_hub_primary" {
  source = "../../modules/event-hub"

  resource_group_name = azurerm_resource_group.primary.name
  location            = local.primary_location
  environment         = local.environment
  namespace_name      = "evhns-civic-${local.environment}"
  sku                 = "Premium"
  capacity            = 4

  event_hubs = {
    telemetry = {
      partition_count   = 8
      message_retention = 7
      status            = "Active"
      consumer_groups   = ["$Default", "analytics", "digital-twin", "monitoring", "ml-training"]
      capture_enabled   = true
    }
    events = {
      partition_count   = 8
      message_retention = 7
      status            = "Active"
      consumer_groups   = ["$Default", "governance", "emergency", "audit"]
    }
    alerts = {
      partition_count   = 4
      message_retention = 90
      status            = "Active"
      consumer_groups   = ["$Default", "emergency-response", "notification", "pager-duty"]
      capture_enabled   = true
    }
  }

  capture_storage_account = {
    name          = "civicprodcapture"
    container_name = "eventhub-capture"
  }

  subnet_id           = module.networking_primary.subnet_ids["data"]
  private_dns_zone_id = module.networking_primary.private_dns_zone_ids["eventhub"]
  tags = local.tags
}

# ── DR Region ───────────────────────────────────────────────────

## DR Resource Group
resource "azurerm_resource_group" "dr" {
  name     = "rg-civic-platform-${local.environment}-dr"
  location = local.dr_location
  tags     = merge(local.tags, { role = "disaster-recovery" })
}

## DR Networking
module "networking_dr" {
  source = "../../modules/networking"

  resource_group_name = azurerm_resource_group.dr.name
  location            = local.dr_location
  vnet_name           = "vnet-civic-${local.environment}-dr"
  vnet_address_space  = ["10.64.0.0/16"]

  subnets = {
    system = {
      address_prefixes  = ["10.64.1.0/24"]
      service_endpoints = ["Microsoft.Storage", "Microsoft.KeyVault"]
    }
    services = {
      address_prefixes  = ["10.64.2.0/22"]
      service_endpoints = ["Microsoft.Storage", "Microsoft.KeyVault"]
    }
    data = {
      address_prefixes  = ["10.64.6.0/23"]
      service_endpoints = ["Microsoft.Storage"]
    }
    AzureFirewallSubnet = {
      address_prefixes  = ["10.64.254.0/26"]
      service_endpoints = []
    }
  }

  firewall_enabled = true
  firewall_sku_tier = "Standard"
  tags = merge(local.tags, { role = "disaster-recovery" })
}

## DR AKS (standby, min nodes)
module "aks_dr" {
  source = "../../modules/aks"

  resource_group_name = azurerm_resource_group.dr.name
  location            = local.dr_location
  cluster_name        = "aks-civic-${local.environment}-dr"
  kubernetes_version  = "1.29"
  sku_tier            = "Standard"

  vnet_subnet_id = module.networking_dr.subnet_ids["system"]

  system_node_pool = {
    name       = "system"
    vm_size    = "Standard_D4s_v5"
    min_count  = 2
    max_count  = 5
    node_count = 2
    zones      = ["1", "2", "3"]
  }

  user_node_pools = {
    services = {
      vm_size    = "Standard_D8s_v5"
      min_count  = 2
      max_count  = 10
      node_count = 3
      zones      = ["1", "2", "3"]
      node_labels = {
        workload = "services"
      }
    }
    data = {
      vm_size    = "Standard_D4s_v5"
      min_count  = 1
      max_count  = 5
      node_count = 2
      zones      = ["1", "2", "3"]
      node_labels = {
        workload = "data"
      }
    }
  }

  identity_ids = []
  enable_private_cluster = true
  tags = merge(local.tags, { role = "disaster-recovery" })
}

## DR Database (read-replica)
module "database_dr" {
  source = "../../modules/database"

  resource_group_name = azurerm_resource_group.dr.name
  location            = local.dr_location
  environment         = "${local.environment}-dr"

  postgresql = {
    enabled     = true
    server_name = "psql-civic-${local.environment}-dr"
    sku_name    = "GP_Standard_D2s_v3"
    storage_mb  = 262144
    db_name     = "civic_platform"
    admin_login = "civic_admin"
    backup_retention_days = 7
    geo_redundant_backup  = false
    version               = "16"
    create_mode           = "PointInTimeRestore"
    source_server_id      = module.database_primary.postgresql_server_id
  }

  redis = {
    enabled        = false
    cache_name     = ""
    sku_name       = ""
    family         = ""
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

  subnet_id           = module.networking_dr.subnet_ids["data"]
  private_dns_zone_ids = module.networking_dr.private_dns_zone_ids
  tags = merge(local.tags, { role = "disaster-recovery" })
}

# ── Outputs ─────────────────────────────────────────────────────
output "primary_resource_group" {
  value = azurerm_resource_group.primary.name
}

output "primary_aks_cluster" {
  value = module.aks_primary.cluster_name
}

output "primary_acr" {
  value = azurerm_container_registry.primary.name
}

output "primary_key_vault" {
  value = azurerm_key_vault.primary.name
}

output "primary_vnet" {
  value = module.networking_primary.vnet_name
}

output "dr_resource_group" {
  value = azurerm_resource_group.dr.name
}

output "dr_aks_cluster" {
  value = module.aks_dr.cluster_name
}

output "postgresql_server_fqdn" {
  value = module.database_primary.postgresql_server_fqdn
}

output "redis_hostname" {
  value = module.database_primary.redis_hostname
}

output "eventhub_namespace" {
  value = module.event_hub_primary.namespace_name
}
