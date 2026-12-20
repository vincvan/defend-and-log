resource "azurerm_key_vault" "main" {
  name                = "kv-demo"
  location            = "westeurope"
  resource_group_name = "rg-demo"
  tenant_id           = "00000000-0000-0000-0000-000000000000"
  sku_name            = "standard"
}

resource "azurerm_storage_account" "data" {
  name                     = "stdemodata"
  resource_group_name      = "rg-demo"
  location                 = "westeurope"
  account_tier             = "Standard"
  account_replication_type = "LRS"
}

resource "azurerm_log_analytics_workspace" "sec" {
  name                = "law-security-prod"
  location            = "westeurope"
  resource_group_name = "rg-demo"
  sku                 = "PerGB2018"
  daily_quota_gb      = 5
}

resource "azurerm_application_gateway" "edge" {
  name                = "agw-demo"
  location            = "westeurope"
  resource_group_name = "rg-demo"

  sku {
    name     = "Standard_v2"
    tier     = "Standard_v2"
    capacity = 2
  }
}
