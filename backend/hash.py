#import secrets
#print(secrets.token_hex(32))

import bcrypt

password = "ainzooalgown"  # ganti dengan password yang ingin di-hash
hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
print(hashed.decode("utf-8"))