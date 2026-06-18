import type { FlightStatus } from "../api/types";

const COLORS: Record<FlightStatus, string> = {
  scheduled: "#2563eb",
  boarding: "#7c3aed",
  departed: "#0891b2",
  arrived: "#16a34a",
  delayed: "#d97706",
  cancelled: "#dc2626",
};

export function StatusBadge({ status }: { status: FlightStatus }) {
  return (
    <span className="badge" style={{ backgroundColor: COLORS[status] }}>
      {status}
    </span>
  );
}
