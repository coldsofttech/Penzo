import { useCallback, useEffect, useRef, useState } from 'react';
import { listAccounts, listTransferTargets } from '../../api/accounts/index.js';
import { categoriesApi, getMerchantTypes, merchantsApi } from '../../api/categories/index.js';
import { listTransactionMerchants, listTransactions } from '../../api/transactions/index.js';
import { NO_FILTERS, toQuery } from './query.js';

// How long typing must pause before the list is asked for again.
const PAUSE = 250;

/** The filters, sort and page chosen, and what the server answers for them. */
export function useTransactions(pageSize, everyone, accountId, start) {
  const [filters, setFilterValues] = useState(() => ({ ...NO_FILTERS, ...start }));
  const [sort, setSort] = useState({ column: 'date', descending: true });
  const [page, setPage] = useState(0);
  const [picked, setPicked] = useState(null);
  const [data, setData] = useState(null);
  const [lookups, setLookups] = useState(null);
  const [error, setError] = useState('');
  const [version, setVersion] = useState(0);
  const latest = useRef(0);
  const size = picked ?? pageSize;

  const setFilters = (next) => {
    setFilterValues(next);
    setPage(0);
  };
  const sortBy = (column) => {
    // Dates and amounts start with the newest and largest; names start at A.
    const first = column === 'date' || column === 'amount';
    setSort((last) => ({
      column,
      descending: last.column === column ? !last.descending : first,
    }));
    setPage(0);
  };
  const reload = useCallback(() => setVersion((count) => count + 1), []);

  useEffect(() => {
    let current = true;
    Promise.all([
      listAccounts(everyone),
      categoriesApi.list(),
      listTransactionMerchants(everyone),
      merchantsApi.list(),
      getMerchantTypes(),
      listTransferTargets(),
    ]).then(
      ([accounts, categories, merchants, savedMerchants, merchantTypes, targets]) =>
        current &&
        setLookups({ accounts, categories, merchants, savedMerchants, merchantTypes, targets }),
      (failed) => current && setError(failed.message),
    );
    return () => {
      current = false;
    };
  }, [everyone, version]);

  useEffect(() => {
    latest.current += 1;
    const asked = latest.current;
    const timer = setTimeout(
      () =>
        listTransactions(
          toQuery(
            accountId ? { ...filters, account_id: accountId } : filters,
            { page, size },
            sort,
            everyone,
          ),
        ).then(
          (answer) => {
            if (asked !== latest.current) return;
            setError('');
            setData(answer);
            // Deleting the last of a page goes back to the one before.
            if (page && !answer.items.length) setPage(page - 1);
          },
          (failed) => asked === latest.current && setError(failed.message),
        ),
      filters.search ? PAUSE : 0,
    );
    return () => clearTimeout(timer);
  }, [filters, page, size, sort, everyone, accountId, version]);

  const paging = {
    page,
    setPage,
    size,
    setSize: (next) => {
      setPicked(next);
      setPage(0);
    },
  };
  return { data, lookups, error, filters, setFilters, sort, sortBy, paging, reload };
}
