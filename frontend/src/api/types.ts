// Type contracts mirroring the backend's Pydantic response schemas.

export type UserRole = "admin" | "ops" | "viewer";

export type FlightStatus =
  | "scheduled"
  | "boarding"
  | "departed"
  | "arrived"
  | "delayed"
  | "cancelled";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface Flight {
  id: number;
  flight_number: string;
  origin: string;
  destination: string;
  departure_time: string;
  arrival_time: string;
  aircraft: string;
  total_seats: number;
  available_seats: number;
  status: FlightStatus;
  created_at: string;
}

export interface Booking {
  id: number;
  flight_id: number;
  passenger_name: string;
  seat_class: "economy" | "business";
  status: "confirmed" | "cancelled";
  created_at: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}
