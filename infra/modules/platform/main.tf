locals {
  name_prefix = "agentic-${var.environment}"
}

resource "null_resource" "control_plane" {
  triggers = {
    tenant_mode = var.tenant_mode
    aws_region  = var.aws_region
    gcp_region  = var.gcp_region
  }
}

resource "null_resource" "runtime" {
  triggers = {
    tenant_mode = var.tenant_mode
    aws_region  = var.aws_region
    gcp_region  = var.gcp_region
  }
}

output "control_plane_endpoint" {
  value = "https://${local.name_prefix}-control-plane.example.com"
}

output "runtime_endpoint" {
  value = "https://${local.name_prefix}-runtime.example.com"
}
