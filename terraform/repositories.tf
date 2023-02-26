resource "aws_ecr_repository" "nlp_repo_be" {
  name                 = "app-nlp-repo-be"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}