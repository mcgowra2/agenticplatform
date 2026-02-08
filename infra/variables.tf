variable "environment" {
  type        = string
  description = "Deployment environment (dev, uat, prod)."
}

variable "tenant_mode" {
  type        = string
  description = "Single-tenant or multi-tenant deployment mode."
  validation {
    condition     = contains(["single-tenant", "multi-tenant"], var.tenant_mode)
    error_message = "tenant_mode must be single-tenant or multi-tenant."
  }
}

variable "enable_aws" {
  type        = bool
  description = "Enable AWS resources."
  default     = true
}

variable "enable_azure" {
  type        = bool
  description = "Enable Azure resources."
  default     = false
}

variable "enable_gcp" {
  type        = bool
  description = "Enable GCP resources."
  default     = false
}

variable "aws_region" {
  type        = string
  description = "AWS region for deployments."
  default     = "us-east-1"
}

variable "gcp_region" {
  type        = string
  description = "GCP region for deployments."
  default     = "us-central1"
}

variable "azure_subscription_id" {
  type        = string
  description = "Azure subscription ID."
  default     = null
}

variable "azure_tenant_id" {
  type        = string
  description = "Azure tenant ID."
  default     = null
}

variable "gcp_project_id" {
  type        = string
  description = "GCP project ID."
  default     = null
}

variable "skip_credentials_validation" {
  type        = bool
  description = "Skip AWS credential validation for planning in CI."
  default     = true
}

variable "skip_metadata_api_check" {
  type        = bool
  description = "Skip AWS metadata API check for CI."
  default     = true
}
