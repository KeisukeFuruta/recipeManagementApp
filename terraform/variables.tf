variable "aws_region" {
  description = "AWSリージョン"
  type        = string
  default     = "ap-northeast-1"
}

variable "project_name" {
  description = "プロジェクト名（リソース名のプレフィックスに使用）"
  type        = string
  default     = "recipe-app"
}

variable "allowed_cidr_blocks" {
  description = "SSH(22)・HTTP(80)・HTTPS(443)へのアクセスを許可するIPアドレスのリスト（/32 = 1台のIP、自宅Wi-FiのグローバルIPを指定する）"
  type        = list(string)
}

variable "github_repo_url" {
  description = "EC2起動時にcloneするGitHubリポジトリのURL（アプリのDockerfile・docker-compose.prod.yml等を後続のデプロイ作業で配置する置き場所として、起動時にcloneのみ行う）"
  type        = string
  default     = "https://github.com/KeisukeFuruta/recipeManagementApp.git"
}
