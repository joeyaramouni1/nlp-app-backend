# config
variable "AWS_ACCESS_KEY" {
  type = string
}

variable "AWS_SECRET_KEY" {
  type = string
}

# env
variable "APP_ENV" {
  type = string
}

# origins
variable "ALLOWED_ORIGINS" {
  type = string
}

# rds
variable "RDS_USERNAME" {
  type = string
}

variable "RDS_PASSWORD" {
  type = string
}

variable "RDS_ENDPOINT" {
  type = string
}

variable "RDS_PORT" {
  type = string
}

variable "RDS_DB_NAME" {
  type = string
}

# jwt
variable "JWT_SECRET_KEY" {
  type = string
}

variable "JWT_ALGORITHM" {
  type = string
}

# cookie
variable "COOKIE_KEY" {
  type = string
}

variable "COOKIE_SAME_SITE" {
  type = string
}

variable "COOKIE_HTTPONLY" {
  type = string
}

variable "COOKIE_SECURE" {
  type = string
}

# openai
variable "OPENAI_API_KEY" {
  type = string
}

# rollbar
variable "ROLLBAR_TOKEN" {
  type = string
}
