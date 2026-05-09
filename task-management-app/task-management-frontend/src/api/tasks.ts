import api from "./axios";

export interface Task {
  id: number;
  user_id: number;
  title: string;
  description: string;
  status: "pending" | "completed";
  priority: "low" | "medium" | "high";
  created_at: string;
  updated_at: string;
}

export interface TaskListResponse {
  tasks: Task[];
  total: number;
}

export interface TaskCreateData {
  title: string;
  description?: string;
  status?: "pending" | "completed";
  priority?: "low" | "medium" | "high";
}

export interface TaskUpdateData {
  title?: string;
  description?: string;
  status?: "pending" | "completed";
  priority?: "low" | "medium" | "high";
}

export interface TaskFilters {
  search?: string;
  status?: string;
  priority?: string;
  page?: number;
  limit?: number;
}

export const getTasks = async (
  filters: TaskFilters = {}
): Promise<TaskListResponse> => {
  const params = new URLSearchParams();
  if (filters.search) params.append("search", filters.search);
  if (filters.status) params.append("status", filters.status);
  if (filters.priority) params.append("priority", filters.priority);
  if (filters.page) params.append("page", String(filters.page));
  if (filters.limit) params.append("limit", String(filters.limit));

  const response = await api.get<TaskListResponse>(
    `/api/tasks/?${params.toString()}`
  );
  return response.data;
};

export const getTask = async (id: number): Promise<Task> => {
  const response = await api.get<Task>(`/api/tasks/${id}`);
  return response.data;
};

export const createTask = async (data: TaskCreateData): Promise<Task> => {
  const response = await api.post<Task>("/api/tasks/", data);
  return response.data;
};

export const updateTask = async (
  id: number,
  data: TaskUpdateData
): Promise<Task> => {
  const response = await api.put<Task>(`/api/tasks/${id}`, data);
  return response.data;
};

export const deleteTask = async (id: number): Promise<void> => {
  await api.delete(`/api/tasks/${id}`);
};
