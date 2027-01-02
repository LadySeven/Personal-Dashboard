// Defines typed frontend requests for dashboard summary data.
// Keeps dashboard API calls separate from the dashboard's visual components.

import { apiFetch } from "@/lib/api";

/** Summary totals returned by Django for the signed-in owner. */
export interface DashboardSummary {
  active_projects: number;
  in_progress_projects: number;
  hours_this_week: string;
  projects_due_soon: number;
  week_start: string;
  week_end: string;
}

/** Fetch the owner's dashboard summary from Django. */
export async function getDashboardSummary(): Promise<DashboardSummary> {
  return apiFetch<DashboardSummary>("/summary/");
}