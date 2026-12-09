"use client";

import { useState } from "react";

import { PAGINATION_DEFAULTS } from "@/config/constants";

interface UsePaginationOptions {
  initialPage?: number;
  initialPageSize?: number;
}

export function usePagination(options: UsePaginationOptions = {}) {
  const [page, setPage] = useState(
    options.initialPage || PAGINATION_DEFAULTS.PAGE
  );
  const [pageSize, setPageSize] = useState(
    options.initialPageSize || PAGINATION_DEFAULTS.PAGE_SIZE
  );

  const nextPage = () => setPage((prev) => prev + 1);
  const prevPage = () => setPage((prev) => Math.max(1, prev - 1));
  const resetPagination = () => {
    setPage(PAGINATION_DEFAULTS.PAGE);
    setPageSize(options.initialPageSize || PAGINATION_DEFAULTS.PAGE_SIZE);
  };

  return {
    page,
    pageSize,
    setPage,
    setPageSize,
    nextPage,
    prevPage,
    resetPagination,
  };
}
