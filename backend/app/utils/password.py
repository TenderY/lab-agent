import bcrypt


def hash_password(password: str) -> str:
    """对密码进行哈希处理"""
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed_password.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码是否匹配"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# if __name__ == "__main__":
#     # 测试哈希和验证功能
#     password = "123"
#     hashed = hash_password(password)
#     print(f"原始密码: {password}")
#     print(f"哈希后的密码: {hashed}")