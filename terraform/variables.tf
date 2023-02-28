# config
variable "AWS_ACCESS_KEY" {
  type = string
}

variable "AWS_SECRET_KEY" {
  type = string
}

# rds
variable "USE_RDS" {
  type = string
}

variable "RDS_USERNAME" {
  type = string
}

variable "RDS_PASSWORD" {
  type = string
}

variable "RDS_ENDPOINT" {
  type = string
}

# jwt
variable "JWT_SECRET_KEY" {
  type = string
}

variable "JWT_ALGORITHM" {
  type = string
}

