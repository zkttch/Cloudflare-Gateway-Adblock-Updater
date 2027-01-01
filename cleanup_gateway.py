# Cloudflare Gateway Adblock Cleaner - Bulk Hagezi Purge
# Description:
# Deletes ALL Cloudflare Gateway policies containing "Hagezi" in their name
# and ALL domain lists starting with "Hagezi".
#
# GitHub: https://github.com/SeriousHoax
# License: MIT

import asyncio
import logging
import aiohttp
import sys

# Import shared configuration and helpers from the main script
from update_gateway import (
    headers, 
    base_url, 
    get_all_paginated, 
    async_delete_lists_batch,
    api_request,
    check_api_response
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    logger.info("🎬 Starting Cloudflare Gateway Hagezi Bulk Cleaner...")
    logger.info("⚠️ This script will DELETE ALL policies and lists containing 'Hagezi' in their name!\n")

    # 1. Fetch all current policies and lists ONCE
    logger.info("📡 Fetching current Cloudflare Gateway Blocking policies and lists...")
    try:
        all_policies = get_all_paginated(f"{base_url}/rules")
        all_lists = get_all_paginated(f"{base_url}/lists")
        logger.info(f"📋 Found {len(all_policies)} policies and {len(all_lists)} lists total.\n")
    except Exception as e:
        logger.error(f"🚫 Failed to fetch initial data: {e}")
        sys.exit(1)

    # 2. Identify policies to delete (any policy with "Hagezi" in its name)
    policies_to_delete = [
        p for p in all_policies 
        if "hagezi" in p.get('name', '').lower()
    ]

    # 3. Identify lists to delete (any list starting with "Hagezi")
    lists_to_delete = [
        l for l in all_lists 
        if l.get('name', '').lower().startswith("hagezi")
    ]

    # --- Step A: Delete Policies ---
    if policies_to_delete:
        logger.info(f"🗑️ Found {len(policies_to_delete)} Hagezi policy/policies to delete:")
        for policy in policies_to_delete:
            logger.info(f"  ❌ Deleting policy: '{policy['name']}' (ID: {policy['id']})")
            try:
                resp = api_request('DELETE', f"{base_url}/rules/{policy['id']}")
                check_api_response(resp, f"deleting policy {policy['name']}")
            except Exception as e:
                logger.error(f"  🚫 Failed to delete policy {policy['name']}: {e}")
    else:
        logger.info("ℹ️ No Hagezi policies found to delete.")

    logger.info("")

    # --- Step B: Delete Lists ---
    if lists_to_delete:
        logger.info(f"🗑️ Found {len(lists_to_delete)} lists starting with 'Hagezi' to delete. Deleting in parallel...")
        await async_delete_lists_batch(lists_to_delete)
    else:
        logger.info("ℹ️ No lists starting with 'Hagezi' found to delete.")

    logger.info("\n✨ Bulk Purge completed successfully!")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\n🛑 Cleanup cancelled by user.")
    except Exception as e:
        logger.error(f"🚫 Unexpected error: {e}", exc_info=True)
