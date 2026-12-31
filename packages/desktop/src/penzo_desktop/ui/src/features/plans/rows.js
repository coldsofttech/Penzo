export const NONE = 'No limit';

/** `[name, free, pro]` rows of the plan limits. */
export function limitRows({ families, profiles, accounts, ...own }) {
  const each = (group) => `${accounts.adult[group]} / ${accounts.junior[group]}`;
  return [
    ['Families on one computer', families, NONE],
    ['Adult / junior profiles per family', `${profiles.adult} / ${profiles.junior}`, NONE],
    ['Current accounts (adult / junior)', each('current'), NONE],
    ['Savings and other accounts (adult / junior)', each('savings'), NONE],
    ['Credit card and finance accounts (adult / junior)', each('credit'), NONE],
    ['Your own banks and companies', own.custom_institutions, NONE],
    ['Your own merchants', own.custom_merchants, NONE],
    ['Your own categories', own.custom_categories, NONE],
    ['Your own subcategories, per category', own.subcategories, NONE],
  ];
}

const count = (value) => value?.toLocaleString('en-GB') ?? 'More';

/** `[name, free, pro]` rows of the built-in content, each cell a count and what it holds. */
export function contentRows(content) {
  const row = (name, kind, free, pro) => [
    name,
    [count(content[kind].free), free],
    [count(content[kind].pro), pro],
  ];
  const { categories, subcategories } = content;
  return [
    row(
      'Banks and companies',
      'institutions',
      'Five leading banks each in the UK (Monzo, HSBC, Lloyds, Barclays, NatWest), India (HDFC, ICICI, SBI, Axis, Kotak) and the US (Chase, Bank of America, Wells Fargo, Citi, Capital One)',
      'Adds more UK banks, building societies and cards (such as Santander, Nationwide, Halifax, Starling, American Express) and payment services (such as PayPal, Wise, Klarna, Paytm)',
    ),
    [
      'Categories / subcategories',
      [`${count(categories.free)} / ${count(subcategories.free)}`, 'The everyday essentials'],
      [
        categories.pro === null ? 'More' : `${count(categories.pro)} / ${count(subcategories.pro)}`,
        'Adds areas such as eating out, shopping, health, insurance, holidays, savings and tax',
      ],
    ],
    row('Category icons', 'icons'),
    row('Profile avatars', 'avatars'),
    row(
      'Merchant types',
      'merchant_types',
      'Shop, utility, transport, person, company, other',
      'Adds types such as food and drink, travel, healthcare, subscription and government',
    ),
    [
      'Recognised merchants',
      [count(content.merchants.free), 'Common names'],
      ['More', 'Adds worldwide names and local lists for the UK, India and the US'],
    ],
  ];
}

const YES = true;
const NO = false;

/** What the built-in rules cover. Pro's number shows only when the add-on gives it. */
function ruleRow({ free, pro }) {
  return [
    'Rules engine: built-in categorisation rules',
    [
      `Basic: ${count(free)} rules`,
      'Common income such as salary, interest and refunds, household bills, transport, groceries, cash and transfers',
    ],
    [
      pro === null ? 'Advanced' : `Advanced: ${count(pro)} rules`,
      'Everything in Free, plus eating out, shopping, health, insurance, savings, loans, tax, subscriptions, holidays and more, with UK, US and India bank wording',
    ],
  ];
}

/** `[name, free, pro]` rows of the features. */
export const featureRows = ({ rules }) => [
  ['CSV and PDF statement import', YES, YES],
  ['Import several files at once', NO, YES],
  ['Running balance check on import', NO, YES],
  ['Encrypted copy of each imported statement, included in the family export', YES, YES],
  ['Latest balance of each account, with its date', YES, YES],
  ['Statement history on each account', YES, YES],
  ['View an original CSV or PDF statement', NO, YES],
  ['Masked sample of a statement that is not read correctly, to send to support', NO, YES],
  ['Undo a whole statement import', NO, YES],
  ['Delete a single imported transaction', YES, YES],
  ['Regular payments, with suggestions, amount changes and missed payments', NO, YES],
  ['Find and track months with no statement, with a Home widget', NO, YES],
  ['Change one transaction’s category', YES, YES],
  ['Change many at once', NO, YES],
  ['Approve, merge and dismiss many at once', NO, YES],
  ['Export transactions to CSV', YES, YES],
  ['Export transactions to Excel and PDF', NO, YES],
  ['Export your family’s own data as CSV or JSON', YES, YES],
  ['Remote: use Penzo from your phone or another computer while it is open', NO, YES],
  ['Remote over your network (LAN), Tailscale or Cloudflared', NO, YES],
  ['Remote connection by QR code, with an optional pairing code', NO, YES],
  ['Suggested transfers and card payments', NO, YES],
  ['Link refunds to their payments', NO, YES],
  ['Family main currency', YES, YES],
  ['Exchange rate and fee on your transfers between currencies', YES, YES],
  ['Accounts that hold several currencies', NO, YES],
  ['Show balances and totals converted into one currency', NO, YES],
  ['Automatic exchange rates (Frankfurter)', NO, YES],
  ['Past transactions converted at their date’s rate', NO, YES],
  ['Fixed or manual rates for each currency pair', NO, YES],
  ['Exchange rates kept for offline use', NO, YES],
  ruleRow(rules),
  ['Rules engine: your own rules, with previews and past updates', NO, YES],
  ['Rules engine: shows why a transaction has its category', NO, YES],
  ['Rules engine: learns from your category changes', NO, YES],
  ['Rules engine: files repeating payments', NO, YES],
  ['Your own merchant keywords', NO, YES],
];

/** `[name, free, pro]` rows of views and reporting. */
export const reportingRows = () => [
  ['Home summary: income, spending, left and top categories', YES, YES],
  ['Report by month and year', YES, YES],
  ['Spending by category and subcategory table', YES, YES],
  ['Choose the day months start on', YES, YES],
  ['Views follow profile visibility', YES, YES],
  ['Report by day, week or custom range', NO, YES],
  ['Choose the day weeks start on', NO, YES],
  ['Calendar with daily totals', NO, YES],
  ['Donut, pie and bar charts, with a Home widget', NO, YES],
  ['Column, treemap, trend and stacked charts', NO, YES],
  ['Charts that open into subcategories and merchants', NO, YES],
  ['Report grouped by account', NO, YES],
  ['Money in / Money out by account or bank', YES, YES],
  ['Money in / Money out trend, top categories and merchants', NO, YES],
  ['Compare with the period before', NO, YES],
  ['Account balance trends and grouping by bank', NO, YES],
  ['Transfer totals by route', NO, YES],
  ['Currency overview and net worth widgets', NO, YES],
];
