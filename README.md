# NorthVPN 0.3.0

Windows installer is built automatically by GitHub Actions on every push to main.

1. Open the Actions tab.
2. Open the latest successful "Build NorthVPN for Windows" run.
3. Download the "NorthVPN-Setup" artifact ZIP and extract NorthVPN-Setup.exe.

The installer includes the official WireGuard for Windows x64 MSI downloaded from download.wireguard.com and checksum-verified in CI.

Important: NorthVPN is a client, not a VPN service. It requires a valid WireGuard .conf from a VPN server. The installer cannot create a remote VPN endpoint or provide internet routing by itself. Import the config in the app after installation. Never publish .conf files or private keys.

Official WireGuard download information: https://www.wireguard.com/install/
