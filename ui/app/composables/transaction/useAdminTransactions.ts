import type { TransactionResponse, BookingStatsResponse, BookingForm, Transaction } from "~/utils/types/booking"
import { API_ENDPOINTS } from '~/utils/api/api'

const AdminBookingRequests = new Map<string, Promise<TransactionResponse>>()

export const useAdminTransactions = () => {

    const { apiFetch } = useApiFetch()

    const fetchAdminBookingsList = async (
        {
            force = false,
            page = 1,
            search,
            status,
            rental_period,
            sort,
        }: {
            force?: boolean
            page?: number
            search?: string
            status?: string
            rental_period?: string
            sort?: string
        } = {}
    ): Promise<TransactionResponse> => {

        const cacheKey =
            `admin-bookings-page-${page}` +
            `-search-${search ?? "all"}` +
            `-status-${status ?? "all"}` +
            `-rental-period-${rental_period ?? "all"}` +
            `-sort-${sort ?? "newest"}`

        // Prevent duplicate requests
        const existingRequest = AdminBookingRequests.get(cacheKey)

        if (!force && existingRequest) {
            return existingRequest
        }

        const params = new URLSearchParams()

        params.append("page", String(page))

        if (search) {
            params.append("search", search)
        }

        if (status) {
            params.append("status", status)
        }

        if (rental_period) {
            params.append("rental_period", rental_period)
        }

        if (sort) {
            params.append("sort", sort)
        }

        const request = apiFetch<TransactionResponse>(
            `/admin/bookings/?${params.toString()}`
        )
            .finally(() => {
                AdminBookingRequests.delete(cacheKey)
            })

        AdminBookingRequests.set(cacheKey, request)

        return request
    }

    const createBooking = async (form: BookingForm) => {
        const response = await apiFetch<BookingForm>(
            API_ENDPOINTS.BOOKINGS.CREATE,
            {
                method: 'POST',
                body: form,
            }
        )

        return response
    }

    const updateBooking = async (
        bookingId: string,
        form: Partial<BookingForm>
    ): Promise<Transaction> => {
        const response = await apiFetch<Transaction>(
            API_ENDPOINTS.BOOKINGS.UPDATE(bookingId),
            {
                method: 'PATCH',
                body: form,
            }
        )

        return response
    }

    const deleteBooking = async (bookingId: string): Promise<void> => {
        await apiFetch(
            API_ENDPOINTS.BOOKINGS.DELETE(bookingId),
            {
                method: 'DELETE',
            }
        )

    }

    const issueRefund = async (
        bookingReference: string,
        note = '',
    ): Promise<Transaction> => {
        const response = await apiFetch<Transaction>(
            API_ENDPOINTS.BOOKINGS.REFUND(bookingReference),
            {
                method: 'POST',
                body: { note },
            },
        )

        return response
    }

    const fetchBookingStats = async (): Promise<BookingStatsResponse> => {
        return await apiFetch<BookingStatsResponse>('/admin/bookings/stats/')
    }

    return {
        fetchAdminBookingsList,
        fetchBookingStats,
        createBooking,
        updateBooking,
        deleteBooking,
        issueRefund,
    }
}
