resource dataStorage 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: 'stbindemo'
  location: 'westeurope'
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
}
