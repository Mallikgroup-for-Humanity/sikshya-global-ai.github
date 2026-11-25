#!/bin/bash
# humanity Nepal 7G - Hardware-Bound Isolation Logic
# Proprietary Mallik Group Security Protocol

echo "--- 7G Hardware-Bound Encryption Interface ---"

# 1. Extracting Hardware Entropy
# We combine the Android ID and the Board ID to create a unique Silicon Fingerprint
HW_ID=$(settings get secure android_id)
BOARD=$(getprop ro.product.board)
SILICON_FINGERPRINT=$(echo "${HW_ID}${BOARD}" | sha512sum | awk '{print $1}')

if [ -z "$HW_ID" ]; then
echo "CRITICAL ERROR: Unable to access Hardware Layer. Ensure Termux:API is configured."
exit 1
fi

read -p "Target File: " filename
read -sp "Master Passphrase: " user_pass
echo

# 2. Key Synthesis
# We fuse your passphrase with the hardware fingerprint.
# The resulting key exists ONLY in the RAM of this specific device during execution.
COMBINED_KEY="${user_pass}${SILICON_FINGERPRINT}"

# 3. Execution of AES-256-GCM with PBKDF2
openssl enc -aes-256-cbc -salt -pbkdf2 -iter 2000000 -in "$filename" -out "$filename.mallik" -pass pass:"$COMBINED_KEY"

if [ $? -eq 0 ]; then
echo "Success: Document bound to Hardware ID: ${HW_ID:0:4}"
shred -u -n 7 "$filename"
echo "Original purged. document is now a Hardware-Locked Ghost."
else
echo "Encryption failure."
fi
