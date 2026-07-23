# SSH接続用のキーペアを自動生成
resource "tls_private_key" "main" {
  algorithm = "RSA"
  rsa_bits  = 4096
}

# 生成した秘密鍵をローカルファイルに保存（SSH接続時に使用。.gitignore対象）
resource "local_file" "private_key" {
  content         = tls_private_key.main.private_key_pem
  filename        = "${path.module}/${var.project_name}-key.pem"
  file_permission = "0600"
}

# 公開鍵をAWSに登録
resource "aws_key_pair" "main" {
  key_name   = "${var.project_name}-key"
  public_key = tls_private_key.main.public_key_openssh
}

# EC2インスタンス本体
# ※ docs/aws-infra-design.md の方針通り、フロント・バック・DBを1台に同居させる構成。
#   Nginx・Django・MySQLの3コンテナ（docker-compose.prod.yml、未作成）は今後のアプリデプロイ作業で用意する。
#   ここではDocker・Docker Composeの導入とリポジトリのcloneまでを起動時に行う。
resource "aws_instance" "main" {
  # Amazon Linux 2023 AMI（ap-northeast-1）。IDを固定し、最新版を自動取得するdata sourceは使わない。
  # data sourceでmost_recent = trueにしていると、新しいAMIが公開されるたびに次のterraform applyで
  # インスタンスが強制的に置き換えられ、EBSのデータ（MySQL・アップロード画像）が失われるため
  ami                    = "ami-0e04743e8e9c72c4a"
  instance_type          = "t3.micro" # 無料枠対象（docs/aws-infra-design.md参照。このAWSアカウントではt2.microは対象外だった）
  key_name               = aws_key_pair.main.key_name
  vpc_security_group_ids = [aws_security_group.ec2.id]

  root_block_device {
    volume_size = 30 # GB（無料枠: 30GBまで）
  }

  # EC2起動時に自動実行されるセットアップスクリプト（Docker導入まで。アプリのデプロイは別途行う）
  user_data = <<-EOF
#!/bin/bash
set -e
exec > /var/log/user-data.log 2>&1

echo "=== Docker インストール ==="
dnf install -y docker
systemctl enable docker
systemctl start docker
usermod -aG docker ec2-user

echo "=== Docker Compose プラグイン インストール ==="
mkdir -p /usr/local/lib/docker/cli-plugins
curl -SL https://github.com/docker/compose/releases/download/v2.29.7/docker-compose-linux-x86_64 \
  -o /usr/local/lib/docker/cli-plugins/docker-compose
chmod +x /usr/local/lib/docker/cli-plugins/docker-compose

echo "=== Git インストール・リポジトリclone ==="
dnf install -y git
git clone ${var.github_repo_url} /opt/recipe-app
chown -R ec2-user:ec2-user /opt/recipe-app

echo "=== セットアップ完了（Docker導入・repo cloneのみ。アプリのデプロイは別途実施） ==="
  EOF

  tags = { Name = "${var.project_name}-server" }
}

# Elastic IP（再起動してもIPが変わらないように固定する）
# ※ コスト一時停止のため無効化中（2026-07-24）。EC2停止中もEIPを保持すると課金対象になるため解放した。
#   再開する場合はこのブロックのコメントを外し、outputs.tfも合わせて戻してterraform applyする
#   （再割り当てにより、再開後のパブリックIPは変わる点に注意。security groupのIP許可設定は影響を受けない）
# resource "aws_eip" "main" {
#   instance = aws_instance.main.id
#   domain   = "vpc"
#
#   tags = { Name = "${var.project_name}-eip" }
# }
