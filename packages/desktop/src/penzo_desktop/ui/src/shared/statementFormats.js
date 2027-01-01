// How a saved statement format is described, on the import and the banks screens.
import { typeLabel } from '../features/accounts/types.js';

export const FORMAT_FIELDS = [
  'date',
  'description',
  'amount',
  'debit',
  'credit',
  'balance',
  'transaction_id',
];

export const formatColumnNames = (mapping) =>
  FORMAT_FIELDS.map((field) => mapping[field]).filter(Boolean);

export const formatFileType = (format) => format.file_type.toUpperCase();

export const formatBank = (format) => format.institution || 'Any bank';

export const formatType = (format) => typeLabel(format.account_type) || 'Any account type';
