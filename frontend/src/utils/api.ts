export interface ApiResponse<T> {
  data: T
  loading: boolean
  error: string | null
}

export interface FetchOptions {
  method?: "GET" | "POST" | "PUT" | "DELETE"
  headers?: Record<string, string>
  body?: any
}

export const fetchApi = async (
  url: string,
  options: FetchOptions = {}
): Promise<ApiResponse<any>> => {
  const defaults: FetchOptions = {
    method: "GET",
    headers: {
      "Content-Type": "application/json",
    },
    ...options,
  }

  const response = await fetch(url, {
    method: defaults.method,
    headers: defaults.headers,
    body: defaults.body ? JSON.stringify(defaults.body) : undefined,
  })

  const data = await response.json()

  if (!response.ok) {
    throw new Error(data.message || "API request failed")
  }

  return { data, loading: false, error: null }
}