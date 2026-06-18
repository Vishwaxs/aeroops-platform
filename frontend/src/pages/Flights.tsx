import { useQuery } from "@tanstack/react-query";
import { listFlights } from "../api/client";
import { FlightTable } from "../components/FlightTable";

export function Flights() {
  const { data, isLoading, isError, refetch, isFetching } = useQuery({
    queryKey: ["flights"],
    queryFn: listFlights,
  });

  return (
    <section>
      <div className="page-head">
        <h1 className="page-title">Flights</h1>
        <button className="btn btn--ghost" onClick={() => void refetch()} disabled={isFetching}>
          {isFetching ? "Refreshing…" : "Refresh"}
        </button>
      </div>

      {isError ? (
        <p className="form-error">Failed to load flights.</p>
      ) : isLoading ? (
        <p className="empty">Loading flights…</p>
      ) : (
        <FlightTable flights={data ?? []} />
      )}
    </section>
  );
}
