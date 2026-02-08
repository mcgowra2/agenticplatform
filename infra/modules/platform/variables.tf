variable "environment" {
  type        = string
  description = "Deployment environment."
}

variable "tenant_mode" {
  type        = string
  description = "Single-tenant or multi-tenant deployment mode."
}

variable "enable_aws" {
  type        = bool
  description = "Enable AWS resources."
}

variable "enable_azure" {
  type        = bool
  description = "Enable Azure resources."
}

variable "enable_gcp" {
  type        = bool
  description = "Enable GCP resources."
}

variable "aws_region" {
  type        = string
  description = "AWS region."
}

variable "gcp_region" {
  type        = string
  description = "GCP region."
}
