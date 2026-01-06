"""
Tally Sync Service
Business logic for Tally data synchronization
"""
from typing import Optional
from datetime import date, datetime
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.repositories.config_repository import ConfigRepository
from app.services.tally_client import TallyClient
from app.core.tdl_generator import TDLGenerator
from app.core.tally_parser import TallyParser
from app.core.logging import logger


class TallySyncService:
    """Service layer for Tally sync operations"""
    
    def __init__(self, db: Session, config_repo: ConfigRepository):
        self.db = db
        self.config_repo = config_repo
        self.is_syncing = False
        self.tally_client = TallyClient()
        self.tdl_generator = TDLGenerator()
        self.parser = TallyParser()
    
    async def full_sync(
        self,
        company: Optional[str] = None,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None
    ):
        """Perform full data synchronization"""
        try:
            self.is_syncing = True
            logger.info(f"Starting full sync for company: {company or 'Active'}")
            
            # 1. Try to get company info (optional - don't fail if Gateway screen)
            company_name = company or "Unknown"
            try:
                company_info = await self.tally_client.get_company_info(company)
                company_name = company_info['name']
                logger.info(f"Connected to company: {company_name}")
            except Exception as e:
                logger.warning(f"Could not get company info (Gateway screen?): {e}")
                logger.info("Continuing with data sync anyway...")
            
            # 2. Sync groups first (no foreign key dependencies)
            await self._sync_groups()
            
            # 3. Sync ledgers (depends on groups)
            await self._sync_ledgers()
            
            # 4. Sync vouchers if dates provided
            if from_date and to_date:
                await self._sync_vouchers(from_date, to_date)
            
            # 5. Save sync metadata
            self.config_repo.set_value('Last Sync Time', datetime.now().isoformat())
            self.config_repo.set_value('Last Sync Company', company_name)
            
            logger.info("Full sync completed successfully")
            
        except Exception as e:
            logger.error(f"Full sync failed: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            raise
        finally:
            self.is_syncing = False
    
    async def _sync_groups(self):
        """Sync group data from Tally"""
        try:
            logger.info("=" * 60)
            logger.info("SYNCING GROUPS")
            logger.info("=" * 60)
            
            # Generate TDL XML
            logger.info("Step 1: Generating TDL XML...")
            xml = self.tdl_generator.generate_group_xml()
            logger.info(f"Generated XML ({len(xml)} chars)")
            
            # Fetch from Tally
            logger.info("Step 2: Fetching from Tally...")
            response = await self.tally_client.fetch_data(xml)
            logger.info(f"Received response ({len(response)} chars)")
            logger.info(f"First 200 chars: {response[:200]}")
            
            # Parse response
            logger.info("Step 3: Parsing response...")
            groups = self.parser.parse_groups(response)
            logger.info(f"Parsed {len(groups)} groups")
            
            if groups:
                logger.info(f"Sample group: {groups[0]}")
            
            # Clear existing data
            logger.info("Step 4: Clearing existing data...")
            result = self.db.execute(text("DELETE FROM mst_group"))
            logger.info(f"Deleted {result.rowcount} existing records")
            
            # Insert new data
            logger.info("Step 5: Inserting new data...")
            inserted = 0
            for group in groups:
                try:
                    self.db.execute(text("""
                        INSERT INTO mst_group (guid, name, parent)
                        VALUES (:guid, :name, :parent)
                    """), group)
                    inserted += 1
                except Exception as e:
                    logger.error(f"Failed to insert group {group.get('name')}: {e}")
            
            # Commit
            logger.info("Step 6: Committing to database...")
            self.db.commit()
            logger.info(f"✅ Successfully synced {inserted} groups")
            
            # Verify
            result = self.db.execute(text("SELECT COUNT(*) FROM mst_group"))
            count = result.scalar()
            logger.info(f"✅ Verified: {count} groups in database")
            
        except Exception as e:
            logger.error(f"❌ Group sync failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise
    
    async def _sync_ledgers(self):
        """Sync ledger data from Tally"""
        try:
            logger.info("=" * 80)
            logger.info("SYNCING LEDGERS - DETAILED DEBUG MODE")
            logger.info("=" * 80)
            
            # Generate TDL XML
            logger.info("Step 1: Generating TDL XML...")
            xml = self.tdl_generator.generate_ledger_xml()
            logger.info(f"Generated XML length: {len(xml)} chars")
            
            # Check TDL format
            if '$$SysName:XML' in xml:
                logger.info("TDL Format: XML (CORRECT)")
            elif '$$SysName:CSV' in xml:
                logger.warning("TDL Format: CSV (OLD - WILL TRUNCATE!)")
            else:
                logger.warning("TDL Format: UNKNOWN")
            
            # Save TDL for debugging
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            with open(f'logs/tdl_request_{timestamp}.xml', 'w', encoding='utf-8') as f:
                f.write(xml)
            logger.info(f"TDL saved to: logs/tdl_request_{timestamp}.xml")
            
            # Fetch from Tally
            logger.info("Step 2: Fetching from Tally...")
            response = await self.tally_client.fetch_data(xml)
            logger.info(f"Received response length: {len(response)} chars")
            logger.info(f"Response size: {len(response) / 1024:.2f} KB")
            
            # Save response for debugging
            with open(f'logs/tally_response_{timestamp}.xml', 'w', encoding='utf-8') as f:
                f.write(response)
            logger.info(f"Response saved to: logs/tally_response_{timestamp}.xml")
            
            # Count tags in response
            fldname_count = response.count('<FLDNAME>')
            logger.info(f"<FLDNAME> tags in response: {fldname_count}")
            
            # Parse response
            logger.info("Step 3: Parsing response...")
            logger.info("Parser method: TallyParser.parse_ledgers()")
            ledgers = self.parser.parse_ledgers(response)
            logger.info(f"Parsed ledgers count: {len(ledgers)}")
            logger.info(f"Expected count: {fldname_count}")
            
            if len(ledgers) != fldname_count:
                logger.error(f"PARSER MISMATCH! Expected {fldname_count}, got {len(ledgers)}")
            else:
                logger.info("Parser count matches response tags!")
            
            if ledgers:
                logger.info(f"First ledger sample: {ledgers[0]}")
                logger.info(f"Last ledger sample: {ledgers[-1]}")
            
            # Clear existing data
            logger.info("Step 4: Clearing existing data...")
            result = self.db.execute(text("DELETE FROM mst_ledger"))
            logger.info(f"Deleted {result.rowcount} existing records")
            
            # Insert new data
            logger.info("Step 5: Inserting new data...")
            inserted = 0
            for ledger in ledgers:
                try:
                    # Insert all 32 fields
                    self.db.execute(text("""
                        INSERT INTO mst_ledger (
                            guid, name, parent, alias, description, notes, 
                            is_revenue, is_deemedpositive, opening_balance, closing_balance,
                            mailing_name, mailing_address, mailing_state, mailing_country, mailing_pincode,
                            email, mobile, it_pan, gstn, 
                            gst_registration_type, gst_supply_type, gst_duty_head, tax_rate,
                            bank_account_holder, bank_account_number, bank_ifsc, bank_swift, 
                            bank_name, bank_branch, bill_credit_period
                        )
                        VALUES (
                            :guid, :name, :parent, :alias, :description, :notes,
                            :is_revenue, :is_deemedpositive, :opening_balance, :closing_balance,
                            :mailing_name, :mailing_address, :mailing_state, :mailing_country, :mailing_pincode,
                            :email, :mobile, :it_pan, :gstn,
                            :gst_registration_type, :gst_supply_type, :gst_duty_head, :tax_rate,
                            :bank_account_holder, :bank_account_number, :bank_ifsc, :bank_swift,
                            :bank_name, :bank_branch, :bill_credit_period
                        )
                    """), {
                        'guid': ledger.get('guid'),
                        'name': ledger.get('name'),
                        'parent': ledger.get('parent') or '',
                        'alias': ledger.get('alias') or '',
                        'description': ledger.get('description') or '',
                        'notes': ledger.get('notes') or '',
                        'is_revenue': ledger.get('is_revenue'),
                        'is_deemedpositive': ledger.get('is_deemedpositive'),
                        'opening_balance': ledger.get('opening_balance', 0),
                        'closing_balance': ledger.get('closing_balance', 0),
                        'mailing_name': ledger.get('mailing_name') or '',
                        'mailing_address': ledger.get('mailing_address') or '',
                        'mailing_state': ledger.get('mailing_state') or '',
                        'mailing_country': ledger.get('mailing_country') or '',
                        'mailing_pincode': ledger.get('mailing_pincode') or '',
                        'email': ledger.get('email') or '',
                        'mobile': ledger.get('mobile') or '',
                        'it_pan': ledger.get('it_pan') or '',
                        'gstn': ledger.get('gstn') or '',
                        'gst_registration_type': ledger.get('gst_registration_type') or '',
                        'gst_supply_type': ledger.get('gst_supply_type') or '',
                        'gst_duty_head': ledger.get('gst_duty_head') or '',
                        'tax_rate': ledger.get('tax_rate', 0),
                        'bank_account_holder': ledger.get('bank_account_holder') or '',
                        'bank_account_number': ledger.get('bank_account_number') or '',
                        'bank_ifsc': ledger.get('bank_ifsc') or '',
                        'bank_swift': ledger.get('bank_swift') or '',
                        'bank_name': ledger.get('bank_name') or '',
                        'bank_branch': ledger.get('bank_branch') or '',
                        'bill_credit_period': ledger.get('bill_credit_period', 0)
                    })
                    inserted += 1
                    
                    # Log progress every 500 records
                    if inserted % 500 == 0:
                        logger.info(f"Inserted {inserted} ledgers...")
                        
                except Exception as e:
                    logger.error(f"Failed to insert ledger {ledger.get('name')}: {e}")
            
            # Commit
            logger.info("Step 6: Committing to database...")
            self.db.commit()
            logger.info(f"✅ Successfully synced {inserted} ledgers")
            
            # Verify
            result = self.db.execute(text("SELECT COUNT(*) FROM mst_ledger"))
            count = result.scalar()
            logger.info(f"✅ Verified: {count} ledgers in database")
            
        except Exception as e:
            logger.error(f"❌ Ledger sync failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise
    
    async def _sync_vouchers(self, from_date: date, to_date: date):
        """Sync voucher data with ledger entries from Tally"""
        try:
            logger.info("=" * 60)
            logger.info(f"SYNCING VOUCHERS WITH ENTRIES ({from_date} to {to_date})")
            logger.info("=" * 60)
            
            # Generate TDL XML
            logger.info("Step 1: Generating TDL XML...")
            # Convert date to Tally format: d-MMM-yyyy (e.g., 1-Apr-2025)
            # Windows doesn't support %-d, use %d and strip leading zero
            from_date_str = from_date.strftime('%d-%b-%Y').lstrip('0')
            to_date_str = to_date.strftime('%d-%b-%Y').lstrip('0')
            xml = self.tdl_generator.generate_voucher_xml(from_date_str, to_date_str)
            logger.info(f"Generated XML ({len(xml)} chars) with dates {from_date_str} to {to_date_str}")
            
            # Fetch from Tally
            logger.info("Step 2: Fetching from Tally...")
            response = await self.tally_client.fetch_data(xml)
            logger.info(f"Received response ({len(response)} chars, {len(response)/1024:.2f} KB)")
            
            # Save response for debugging
            from datetime import datetime
            import os
            os.makedirs('logs', exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            response_file = f"logs/voucher_response_{timestamp}.xml"
            with open(response_file, 'w', encoding='utf-8') as f:
                f.write(response)
            logger.info(f"Response saved to: {response_file}")
            
            # Parse response with new parser
            logger.info("Step 3: Parsing vouchers with all entries...")
            from app.core.voucher_parser import VoucherParser
            vouchers, ledger_entries, inventory_entries, bill_entries, bank_entries = VoucherParser.parse_vouchers_with_entries(response)
            logger.info(f"Parsed {len(vouchers)} vouchers")
            logger.info(f"  - Ledger entries: {len(ledger_entries)}")
            logger.info(f"  - Inventory entries: {len(inventory_entries)}")
            logger.info(f"  - Bill entries: {len(bill_entries)}")
            logger.info(f"  - Bank entries: {len(bank_entries)}")
            
            if vouchers:
                logger.info(f"Sample voucher: {vouchers[0]}")
            
            # Clear existing data
            logger.info("Step 4: Clearing existing data...")
            self.db.execute(text("DELETE FROM trn_bank"))
            logger.info("Cleared trn_bank")
            self.db.execute(text("DELETE FROM trn_bill"))
            logger.info("Cleared trn_bill")
            self.db.execute(text("DELETE FROM trn_inventory"))
            logger.info("Cleared trn_inventory")
            self.db.execute(text("DELETE FROM trn_accounting"))
            logger.info("Cleared trn_accounting")
            result = self.db.execute(text("DELETE FROM trn_voucher"))
            logger.info(f"Deleted {result.rowcount} existing voucher records")
            
            # Insert voucher headers
            logger.info("Step 5: Inserting voucher headers...")
            inserted_vouchers = 0
            for voucher in vouchers:
                try:
                    self.db.execute(text("""
                        INSERT INTO trn_voucher (
                            guid, date, voucher_type, voucher_number,
                            reference_number, reference_date, narration, 
                            party_name, place_of_supply,
                            is_invoice, is_accounting_voucher, 
                            is_inventory_voucher, is_order_voucher
                        )
                        VALUES (
                            :guid, :date, :voucher_type, :voucher_number,
                            :reference_number, :reference_date, :narration,
                            :party_name, :place_of_supply,
                            :is_invoice, :is_accounting_voucher,
                            :is_inventory_voucher, :is_order_voucher
                        )
                    """), {
                        'guid': voucher.get('guid'),
                        'date': voucher.get('date'),
                        'voucher_type': voucher.get('voucher_type'),
                        'voucher_number': voucher.get('voucher_number'),
                        'reference_number': voucher.get('reference_number') or '',
                        'reference_date': voucher.get('reference_date') or None,
                        'narration': voucher.get('narration') or '',
                        'party_name': voucher.get('party_name') or '',
                        'place_of_supply': voucher.get('place_of_supply') or '',
                        'is_invoice': voucher.get('is_invoice'),
                        'is_accounting_voucher': voucher.get('is_accounting_voucher'),
                        'is_inventory_voucher': voucher.get('is_inventory_voucher'),
                        'is_order_voucher': voucher.get('is_order_voucher')
                    })
                    inserted_vouchers += 1
                except Exception as e:
                    logger.error(f"Failed to insert voucher {voucher.get('voucher_number')}: {e}")
            
            logger.info(f"Inserted {inserted_vouchers} voucher headers")
            
            # Insert ledger entries
            logger.info("Step 6: Inserting ledger entries...")
            inserted_ledger = 0
            for entry in ledger_entries:
                try:
                    self.db.execute(text("""
                        INSERT INTO trn_accounting (
                            guid, ledger, amount, amount_forex, currency
                        )
                        VALUES (
                            :guid, :ledger, :amount, :amount_forex, :currency
                        )
                    """), {
                        'guid': entry.get('guid'),
                        'ledger': entry.get('ledger'),
                        'amount': entry.get('amount', 0),
                        'amount_forex': entry.get('amount_forex', 0),
                        'currency': entry.get('currency') or ''
                    })
                    inserted_ledger += 1
                except Exception as e:
                    logger.error(f"Failed to insert ledger entry: {e}")
            
            logger.info(f"Inserted {inserted_ledger} ledger entries")
            
            # Insert inventory entries
            logger.info("Step 7: Inserting inventory entries...")
            inserted_inventory = 0
            for entry in inventory_entries:
                try:
                    self.db.execute(text("""
                        INSERT INTO trn_inventory (
                            guid, item, quantity, rate, amount,
                            additional_amount, discount_amount, godown,
                            tracking_number, order_number, order_duedate
                        )
                        VALUES (
                            :guid, :item, :quantity, :rate, :amount,
                            :additional_amount, :discount_amount, :godown,
                            :tracking_number, :order_number, :order_duedate
                        )
                    """), {
                        'guid': entry.get('guid'),
                        'item': entry.get('item'),
                        'quantity': entry.get('quantity', 0),
                        'rate': entry.get('rate', 0),
                        'amount': entry.get('amount', 0),
                        'additional_amount': entry.get('additional_amount', 0),
                        'discount_amount': entry.get('discount_amount', 0),
                        'godown': entry.get('godown') or '',
                        'tracking_number': entry.get('tracking_number') or '',
                        'order_number': entry.get('order_number') or '',
                        'order_duedate': entry.get('order_duedate')
                    })
                    inserted_inventory += 1
                except Exception as e:
                    logger.error(f"Failed to insert inventory entry: {e}")
            
            logger.info(f"Inserted {inserted_inventory} inventory entries")
            
            # Insert bill entries
            logger.info("Step 8: Inserting bill entries...")
            inserted_bill = 0
            for entry in bill_entries:
                try:
                    self.db.execute(text("""
                        INSERT INTO trn_bill (
                            guid, ledger, name, amount, billtype, bill_credit_period
                        )
                        VALUES (
                            :guid, :ledger, :name, :amount, :billtype, :bill_credit_period
                        )
                    """), {
                        'guid': entry.get('guid'),
                        'ledger': entry.get('ledger') or '',
                        'name': entry.get('name'),
                        'amount': entry.get('amount', 0),
                        'billtype': entry.get('billtype') or '',
                        'bill_credit_period': entry.get('bill_credit_period', 0)
                    })
                    inserted_bill += 1
                except Exception as e:
                    logger.error(f"Failed to insert bill entry: {e}")
            
            logger.info(f"Inserted {inserted_bill} bill entries")
            
            # Insert bank entries
            logger.info("Step 9: Inserting bank entries...")
            inserted_bank = 0
            for entry in bank_entries:
                try:
                    self.db.execute(text("""
                        INSERT INTO trn_bank (
                            guid, ledger, transaction_type, instrument_date,
                            instrument_number, bank_name, amount, bankers_date
                        )
                        VALUES (
                            :guid, :ledger, :transaction_type, :instrument_date,
                            :instrument_number, :bank_name, :amount, :bankers_date
                        )
                    """), {
                        'guid': entry.get('guid'),
                        'ledger': entry.get('ledger') or '',
                        'transaction_type': entry.get('transaction_type') or '',
                        'instrument_date': entry.get('instrument_date'),
                        'instrument_number': entry.get('instrument_number') or '',
                        'bank_name': entry.get('bank_name') or '',
                        'amount': entry.get('amount', 0),
                        'bankers_date': entry.get('bankers_date')
                    })
                    inserted_bank += 1
                except Exception as e:
                    logger.error(f"Failed to insert bank entry: {e}")
            
            logger.info(f"Inserted {inserted_bank} bank entries")
            
            # Commit
            logger.info("Step 10: Committing to database...")
            self.db.commit()
            logger.info(f"✅ Successfully synced {inserted_vouchers} vouchers")
            logger.info(f"   - Ledger entries: {inserted_ledger}")
            logger.info(f"   - Inventory entries: {inserted_inventory}")
            logger.info(f"   - Bill entries: {inserted_bill}")
            logger.info(f"   - Bank entries: {inserted_bank}")
            
            # Verify
            v_count = self.db.execute(text("SELECT COUNT(*) FROM trn_voucher")).scalar()
            l_count = self.db.execute(text("SELECT COUNT(*) FROM trn_accounting")).scalar()
            i_count = self.db.execute(text("SELECT COUNT(*) FROM trn_inventory")).scalar()
            b_count = self.db.execute(text("SELECT COUNT(*) FROM trn_bill")).scalar()
            k_count = self.db.execute(text("SELECT COUNT(*) FROM trn_bank")).scalar()
            logger.info(f"✅ Verified in database:")
            logger.info(f"   - Vouchers: {v_count}")
            logger.info(f"   - Ledger entries: {l_count}")
            logger.info(f"   - Inventory entries: {i_count}")
            logger.info(f"   - Bill entries: {b_count}")
            logger.info(f"   - Bank entries: {k_count}")
            
        except Exception as e:
            logger.error(f"❌ Voucher sync failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise
    
    async def incremental_sync(self, company: str):
        """Perform incremental synchronization"""
        try:
            self.is_syncing = True
            logger.info(f"Starting incremental sync for company: {company}")
            
            # Get last AlterID
            last_master_id = self.config_repo.get_last_alter_id("Master")
            last_transaction_id = self.config_repo.get_last_alter_id("Transaction")
            
            logger.info(f"Last AlterID - Master: {last_master_id}, Transaction: {last_transaction_id}")
            
            # TODO: Implement incremental sync logic
            # 1. Get current AlterID from Tally
            # 2. Compare with last synced
            # 3. Fetch only changed records
            # 4. Update database
            # 5. Update AlterID in config
            
            logger.info("Incremental sync completed")
        except Exception as e:
            logger.error(f"Incremental sync failed: {str(e)}")
            raise
        finally:
            self.is_syncing = False
    
    async def get_sync_status(self):
        """Get current sync status"""
        return {
            "is_running": self.is_syncing,
            "current_operation": "sync" if self.is_syncing else None,
            "progress_percentage": None,
            "last_sync_at": None,
            "last_sync_status": "completed"
        }
    
    async def get_sync_history(self, limit: int = 10):
        """Get sync history"""
        # TODO: Implement sync history tracking
        return []
    
    async def check_tally_connection(self) -> bool:
        """Check if Tally is accessible"""
        try:
            # TODO: Implement Tally connectivity check
            # Send simple XML request to Tally
            return True
        except Exception as e:
            logger.error(f"Tally connection check failed: {str(e)}")
            return False
