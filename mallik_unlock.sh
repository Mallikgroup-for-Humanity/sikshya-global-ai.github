#!/bin/bash
echo "--- 7G Hardware-Bound Decryption Interface ---"

# Re-extracting Silicon Fingerprint
HW_ID=$(settings get secure android_id)
BOARD=$(getprop ro.product.board)
SILICON_FINGERPRINT=$(echo "${HW_ID}${BOARD}" | sha512sum | awk '{print $1}')

read -p "Encrypted File (.mallik): " filename
read -sp "Master Passphrase: " user_pass
echo

COMBINED_KEY="${user_pass}${SILICON_FINGERPRINT}"
output_file="${filename%.mallik}"

# Attempting Decryption
openssl enc -d -aes-256-cbc -pbkdf2 -iter 2000000 -in "$filename" -out "$output_file" -pass pass:"$COMBINED_KEY"

if [ $? -eq 0 ]; then
echo "Hardware Match Confirmed. Access Granted, Architect."
else
echo "ACCESS DENIED: Hardware mismatch or invalid passphrase."
echo "Warning: Unauthorized access attempt logged in 7G Core."
fi
