provider "azurerm" {
  features {
    resource_group {
      prevent_deletion_if_contains_resources = false
    }
    key_vault {
      purge_soft_delete_on_destroy    = true
      recover_soft_deleted_key_vaults = true
    }
    virtual_machine {
      delete_os_disk_on_deletion     = true
      graceful_shutdown              = false
      skip_shutdown_and_force_delete = false
    }
  }
  storage_use_azuread = true
}

provider "azuread" {
}

provider "random" {
}

provider "tls" {
}

terraform {
  backend "azurerm" {
    resource_group_name  = "civic-terraform-rg"
    storage_account_name = "civicterraformstate"
    container_name       = "terraform-state"
    key                  = "civic-platform.tfstate"
  }
}
