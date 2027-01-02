"use client";

// Manages dashboard summary data for client-side components.
// Keeps loading and error state out of the visual components.

import { useEffect, useState } from "react";

import {
  getDashboardSummary,
  type DashboardSummary,
} from "./api";

/** Store the dashboard data and the request's loading or error state. */
export interface DashboardSummaryState {
  summary: DashboardSummary | null;
  isLoading: boolean;
  error: string | null;
}

/** Fetch and expose the signed-in owner's dashboard summary. */
export function useDashboardSummary(): DashboardSummaryState {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let isActive = true;

    /** Load summary data and update state while this component is mounted. */
    async function loadSummary(): Promise<void> {
      try {
        const data = await getDashboardSummary();

        if (isActive) {
          setSummary(data);
        }
      } catch (requestError) {
        if (isActive) {
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Could not load the dashboard summary.",
          );
        }
      } finally {
        if (isActive) {
          setIsLoading(false);
        }
      }
    }

    void loadSummary();

    return () => {
      isActive = false;
    };
  }, []);

  return { summary, isLoading, error };
}