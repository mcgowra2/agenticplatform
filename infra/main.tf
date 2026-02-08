terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.60"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.115"
    }
    google = {
      source  = "hashicorp/google"
      version = "~> 5.44"
    }
  }
}

provider "aws" {
  region = var.aws_region
  skip_credentials_validation = var.skip_credentials_validation
  skip_metadata_api_check     = var.skip_metadata_api_check
}

provider "azurerm" {
  features {}
  subscription_id = var.azure_subscription_id
  tenant_id       = var.azure_tenant_id
}

provider "google" {
  project = var.gcp_project_id
  region  = var.gcp_region
}

module "platform" {
  source = "./modules/platform"

  environment = var.environment
  tenant_mode = var.tenant_mode

  enable_aws   = var.enable_aws
  enable_azure = var.enable_azure
  enable_gcp   = var.enable_gcp

  aws_region   = var.aws_region
  gcp_region   = var.gcp_region
}
