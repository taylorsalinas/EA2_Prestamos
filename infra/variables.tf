variable "region" {
  type    = string
  default = "us-east-1"
}

variable "aws_endpoint" {
  description = "Emulador visto desde la máquina que ejecuta Terraform"
  type        = string
  default     = "http://localhost:4566"
}

variable "internal_endpoint" {
  description = "Emulador visto desde los contenedores de la red ea2-net"
  type        = string
  default     = "http://floci:4566"
}

variable "table_name" {
  type    = string
  default = "ea2-prestamos"
}

variable "stage_name" {
  type    = string
  default = "dev"
}
