import type { Flight } from "../api/types";
import { StatusBadge } from "./StatusBadge";

function formatTime(iso: string): string {
  const date = new Date(iso);
  return Number.isNaN(date.getTime()) ? iso : date.toUTCString().slice(17, 22);
}

export function FlightTable({ flights }: { flights: Flight[] }) {
  if (flights.length === 0) {
    return <p className="empty">No flights match the current view.</p>;
  }

  return (
    <table className="table" aria-label="flights">
      <thead>
        <tr>
          <th>Flight</th>
          <th>Route</th>
          <th>Departs</th>
          <th>Aircraft</th>
          <th>Seats</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {flights.map((flight) => (
          <tr key={flight.id}>
            <td className="mono">{flight.flight_number}</td>
            <td>
              {flight.origin} &rarr; {flight.destination}
            </td>
            <td>{formatTime(flight.departure_time)}</td>
            <td>{flight.aircraft}</td>
            <td>
              {flight.available_seats}/{flight.total_seats}
            </td>
            <td>
              <StatusBadge status={flight.status} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
