import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { FlightTable } from "../src/components/FlightTable";
import type { Flight } from "../src/api/types";

const flight: Flight = {
  id: 1,
  flight_number: "QP1101",
  origin: "BLR",
  destination: "DEL",
  departure_time: "2030-01-01T10:00:00Z",
  arrival_time: "2030-01-01T12:30:00Z",
  aircraft: "A320neo",
  total_seats: 180,
  available_seats: 174,
  status: "scheduled",
  created_at: "2030-01-01T00:00:00Z",
};

describe("FlightTable", () => {
  it("renders a row per flight with route and seat counts", () => {
    render(<FlightTable flights={[flight]} />);
    expect(screen.getByText("QP1101")).toBeInTheDocument();
    expect(screen.getByText("BLR → DEL")).toBeInTheDocument();
    expect(screen.getByText("174/180")).toBeInTheDocument();
    expect(screen.getByText("scheduled")).toBeInTheDocument();
  });

  it("shows an empty state when there are no flights", () => {
    render(<FlightTable flights={[]} />);
    expect(screen.getByText(/no flights/i)).toBeInTheDocument();
  });
});
