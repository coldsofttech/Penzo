import { linkRefund } from '../../api/links/index.js';
import { saveMerchant } from './saveMerchant.js';

/** What follows saving a transaction: keep a chosen merchant, then link a picked payment. */
export async function afterSave({ saved, before, merchants, merchant, paymentId }) {
  // Only a merchant that was chosen is kept, not one Penzo filled in.
  if (merchant) await saveMerchant(merchants, before, saved);
  if (paymentId) await linkRefund(saved.id, paymentId);
}
