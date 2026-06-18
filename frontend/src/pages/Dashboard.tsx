import { useQuery } from "@tanstack/react-query";
import { listBookings, listFlights } from "../api/client";
import { FlightTable } from "../components/FlightTable";
import { StatCard } from "../components/StatCard";

export function Dashboard() {
  const flightsQuery = useQuery({ queryKey: ["flights"], queryFn: listFlights });
  const bookingsQuery = useQuery({ queryKey: ["bookings"], queryFn: listBookings });

  const flights = flightsQuery.data ?? [];
  const bookings = bookingsQuery.data ?? [];

  const availableSeats = flights.reduce((sum, f) => sum + f.available_seats, 0);
  const activeFlights = flights.filter(
    (f) => f.status !== "arrived" && f.status !== "cancelled",
  ).length;
  const confirmedBookings = bookings.filter((b) => b.status === "confirmed").length;

  return (
    <section>
      <h1 className="page-title">Operations Dashboard</h1>

      {flightsQuery.isError ? (
        <p className="form-error">Failed to load flights.</p>
      ) : (
        <div className="stat-grid">
          <StatCard label="Total flights" value={flights.length} />
          <StatCard label="Active flights" value={activeFlights} hint="not arrived/cancelled" />
          <StatCard label="Available seats" value={availableSeats} />
          <StatCard label="Confirmed bookings" value={confirmedBookings} />
        </div>
      )}

      <h2 className="section-title">Upcoming flights</h2>
      {flightsQuery.isLoading ? (
        <p className="empty">Loading flights…</p>
      ) : (
        <FlightTable flights={flights.slice(0, 8)} />
      )}
    </section>
  );
}
