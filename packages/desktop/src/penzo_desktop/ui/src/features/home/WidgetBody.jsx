import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';

/** A widget's content once it has arrived: until then, why not, or that there is none. */
export default function WidgetBody({ error, loading, empty, icon, none, children }) {
  if (error) return <ErrorBanner message={error} />;
  if (loading) return <Skeleton />;
  if (empty) return <EmptyState icon={icon}>{none}</EmptyState>;
  return children;
}
