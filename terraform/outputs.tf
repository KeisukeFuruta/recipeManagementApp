output "instance_public_ip" {
  description = "EC2のパブリックIP（Elastic IPで固定）"
  value       = aws_eip.main.public_ip
}

output "ssh_command" {
  description = "SSH接続コマンド例"
  value       = "ssh -i ${var.project_name}-key.pem ec2-user@${aws_eip.main.public_ip}"
}
