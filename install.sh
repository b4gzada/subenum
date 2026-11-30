#!/bin/bash
# install.sh - Smart, PEP 668 compliant installer for Subenum

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${GREEN}[+] Subenum Installer${NC}"
echo "========================="

# Get the absolute path of the directory where this script is located
INSTALL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$INSTALL_DIR/venv"

# 1. Create a local virtual environment to bypass PEP 668 (externally-managed-environment)
echo -e "${CYAN}[*] Setting up isolated Python environment...${NC}"
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
    echo -e "${GREEN}[✔] Virtual environment created at ${VENV_DIR}${NC}"
else
    echo -e "${GREEN}[✔] Virtual environment already exists.${NC}"
fi

# 2. Install dependencies directly into the local venv (No system pollution!)
echo -e "${CYAN}[*] Installing dependencies from requirements.txt...${NC}"
"$VENV_DIR/bin/pip" install --upgrade pip > /dev/null
"$VENV_DIR/bin/pip" install -r "$INSTALL_DIR/requirements.txt"
echo -e "${GREEN}[✔] Dependencies installed successfully.${NC}"

# 3. Determine installation path for the executable wrapper
if [ "$EUID" -eq 0 ]; then
    BIN_DIR="/usr/local/bin"
else
    BIN_DIR="$HOME/.local/bin"
    mkdir -p "$BIN_DIR"
    
    # Ensure ~/.local/bin is in PATH
    if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
        echo -e "${YELLOW}[!] $BIN_DIR is not in your PATH.${NC}"
        if [ -n "$ZSH_VERSION" ]; then
            SHELL_RC="$HOME/.zshrc"
        elif [ -n "$BASH_VERSION" ]; then
            SHELL_RC="$HOME/.bashrc"
        else
            SHELL_RC="$HOME/.profile"
        fi
        echo "export PATH=\"$BIN_DIR:\$PATH\"" >> "$SHELL_RC"
        echo -e "${GREEN}[+] Added $BIN_DIR to PATH in ${SHELL_RC}${NC}"
        export PATH="$BIN_DIR:$PATH"
    fi
fi

# 4. Create the executable wrapper in the bin directory
WRAPPER_PATH="$BIN_DIR/subenum"

cat > "$WRAPPER_PATH" << EOF
#!/bin/bash
# Subenum wrapper script - executes main.py using the local isolated Python environment
exec "$VENV_DIR/bin/python3" "$INSTALL_DIR/main.py" "\$@"
EOF

chmod +x "$WRAPPER_PATH"
echo -e "${GREEN}[✔] Created executable command at ${WRAPPER_PATH}${NC}"

# 5. Setup configuration (.env)
CONFIG_DIR="$HOME/.config/subenum"
mkdir -p "$CONFIG_DIR"
ENV_FILE="$CONFIG_DIR/.env"

setup_env() {
    echo -e "${CYAN}[*] Please enter your API keys to unlock Tier 2 sources (press Enter to skip any):${NC}"
    read -p "VirusTotal API Key: " VT_KEY
    read -p "AlienVault OTX API Key: " AV_KEY
    read -p "URLScan API Key: " US_KEY
    read -p "GitHub Personal Access Token: " GH_KEY

    cat > "$ENV_FILE" << EOF
# Subenum API Keys
VIRUSTOTAL_API_KEY=$VT_KEY
ALIENVAULT_API_KEY=$AV_KEY
URLSCAN_API_KEY=$US_KEY
GITHUB_TOKEN=$GH_KEY
EOF
    echo -e "${GREEN}[+] Configuration saved at ${ENV_FILE}${NC}"
}

if [ -f "$ENV_FILE" ]; then
    echo -e "${YELLOW}[!] Existing config file found at ${ENV_FILE}${NC}"
    read -p "Do you want to update your API keys? (y/N): " update_keys
    if [[ "$update_keys" =~ ^[Yy]$ ]]; then
        setup_env
    else
        echo -e "${GREEN}[+] Keeping existing configuration.${NC}"
    fi
else
    setup_env
fi

# 6. Verify installation
echo ""
echo "========================="
if command -v subenum &> /dev/null; then
    echo -e "${GREEN}[✔] Subenum installed successfully!${NC}"
    echo -e "${GREEN}[✔] Tool moved to bin folder and ready to use.${NC}"
    echo -e "${GREEN}[✔] Run 'subenum --help' to get started.${NC}"
else
    echo -e "${YELLOW}[!] Installation complete, but 'subenum' is not yet in PATH.${NC}"
    echo -e "${YELLOW}[!] Run 'source $SHELL_RC' or open a new terminal to use the 'subenum' command.${NC}"
fi