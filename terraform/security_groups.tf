# アプリにログイン機能がない（docs/requirements.md参照）ため、
# 80番(HTTP)も22番(SSH)と同様に自宅Wi-FiのIPのみに制限する（docs/aws-infra-design.md参照）
resource "aws_security_group" "ec2" {
  name        = "${var.project_name}-sg"
  description = "recipeManagementApp EC2 security group"

  # SSH接続（サーバー管理用）
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = var.allowed_cidr_blocks
  }

  # HTTP（ブラウザからNginx経由でアクセスするため）
  ingress {
    description = "HTTP (Nginx)"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = var.allowed_cidr_blocks
  }

  # HTTPS（将来のLet's Encrypt対応用に開けておく。当面未使用）
  ingress {
    description = "HTTPS (future use)"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = var.allowed_cidr_blocks
  }

  # アウトバウンド（パッケージインストール・git clone等に必要なため全許可）
  egress {
    description = "All outbound"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-sg" }
}
