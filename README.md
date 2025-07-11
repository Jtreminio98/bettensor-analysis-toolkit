# Bettensor Prediction Analysis Toolkit

This toolkit provides a set of scripts to query the Bettensor network (subnet 30) for sports betting predictions, store them in a local database, and analyze the consensus among miners.

## Project Overview

The primary goal of this project is to gather and analyze sports betting predictions from various miners on the Bittensor network. This data can be used to identify consensus picks, track miner performance, and potentially inform betting decisions.

The toolkit is designed to be robust, with features to handle different miner protocols and to provide clear feedback on the state of the network and the data extraction process.

## How It Works

The main script, `get_predictions_improved.py`, performs the following actions:

1.  **Connects to the Bittensor Network:** It establishes a connection to the `finney` mainnet and specifically targets subnet 30.
2.  **Loads Wallet Configuration:** It loads your Bittensor wallet information from the `config/wallet_config.py` file.
3.  **Queries Active Miners:** It identifies all active miners on the subnet and queries them for their current sports betting predictions.
4.  **Handles Multiple Protocols:** It attempts to communicate with miners using several different synapse protocols to maximize the chances of a successful response.
5.  **Stores Predictions:** It stores all collected predictions in a local SQLite database (`data/bettensor/validator/state/validator.db`).
6.  **Analyzes Consensus:** It analyzes the collected predictions to identify games with a strong consensus among miners.
7.  **Saves Results:** It saves the raw prediction data to a JSON file in the `logs` directory.

## How to Use

1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Configure Your Wallet:**
    -   Copy the `config/wallet_config.py.template` file to `config/wallet_config.py`.
    -   Edit `config/wallet_config.py` to include your `coldkey_name` and `hotkey_name`.

3.  **Register Your Wallet:**
    -   Ensure your wallet has enough TAO to pay the registration fee. You can check the current fee by running `btcli s recycle_cost --netuid 30`.
    -   Register your wallet on subnet 30 of the `finney` network by running:
        ```bash
        btcli s register --netuid 30 --wallet.name YOUR_WALLET_NAME --wallet.hotkey YOUR_HOTKEY_NAME --subtensor.network finney
        ```

4.  **Run the Script:**
    ```bash
    python get_predictions_improved.py
    ```

## What We Learned

Throughout our debugging process, we encountered and resolved several issues. This was a valuable learning experience that highlighted the importance of:

*   **Correct Network Configuration:** The Bittensor network has both a `test` and a `finney` (mainnet) network. It is crucial to ensure that both your `btcli` and your scripts are configured to use the correct network for the subnet you are targeting.
*   **Wallet Registration:** Before you can interact with a subnet, your wallet's hotkey must be registered on that specific subnet. This is a security measure to prevent unauthorized access.
*   **Sufficient Balance:** All transactions on the Bittensor network, including registration, require a small fee paid in TAO. It is important to ensure that your wallet has a sufficient balance to cover these fees.
*   **Robust Error Handling:** The Bittensor network is a complex, decentralized system. Scripts that interact with it should have robust error handling to gracefully manage issues like network timeouts, invalid transactions, and unresponsive miners.
*   **Interactive Prompts:** The `btcli` tool often uses interactive prompts for confirmation. When running `btcli` commands from a script, it is important to use the `--no_prompt` flag to avoid hanging the script.

## Troubleshooting

*   **`Insufficient balance` error:** This means your wallet does not have enough TAO to pay the registration fee. You will need to send TAO to your coldkey address to proceed.
*   **`Invalid Transaction` error:** This can be caused by several issues, including:
    *   A temporary problem with the Bittensor network.
    *   An issue with the specific subtensor node you are connected to.
    *   An incorrect wallet configuration.
*   **`Wallet not registered` error:** This means your hotkey is not registered on the subnet you are trying to access. You will need to run the `btcli s register` command to register it.

---

This `README.md` file provides a comprehensive overview of the project and the lessons we learned. You can now add this file to your Git repository and push it to a remote server.