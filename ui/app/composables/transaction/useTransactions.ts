import type { TransactionResponse, Transaction } from "~/utils/types/booking"

const TransactionRequests = new Map<string, Promise<TransactionResponse>>()
const TransactionDetailRequests = new Map<string, Promise<Transaction>>()

export const useTransactions = () => {
    const { apiFetch } = useApiFetch()

    const fetchTransactionsList = async (
        {
            force = false,
            page = 1,
            search,
            status,
            sort,
        }: {
            force?: boolean
            page?: number
            search?: string
            status?: string
            sort?: string
        } = {}
    ): Promise<TransactionResponse> => {

        const cacheKey =
            `transactions-page-${page}` +
            `-search-${search ?? "all"}` +
            `-status-${status ?? "all"}` +
            `-sort-${sort ?? "newest"}`

        const existingRequest = TransactionRequests.get(cacheKey)

        if (!force && existingRequest) {
            return existingRequest
        }

        const params = new URLSearchParams()

        params.append("page", String(page))

        if (search) params.append("search", search)
        if (status) params.append("status", status)
        if (sort) params.append("sort", sort)

        const request = apiFetch<TransactionResponse>(
            `/bookings/?${params.toString()}`
        )
            .finally(() => {
                TransactionRequests.delete(cacheKey)
            })

        TransactionRequests.set(cacheKey, request)

        return request
    }

    const fetchTransactionDetail = async (
        bookingReference: string,
        force = false
    ): Promise<Transaction> => {

        const cacheKey = `transaction-detail-${bookingReference}`

        const existingRequest = TransactionDetailRequests.get(cacheKey)

        if (!force && existingRequest) {
            return existingRequest
        }

        const request = apiFetch<Transaction>(
            `/bookings/${bookingReference}/`
        )
            .finally(() => {
                TransactionDetailRequests.delete(cacheKey)
            })

        TransactionDetailRequests.set(cacheKey, request)

        return request
    }

    const cancelTransaction = async (
        bookingReference: string,
        reason: string,
    ): Promise<Transaction> => {
        const booking = await apiFetch<Transaction>(
            `/bookings/${bookingReference}/cancel/`,
            {
                method: 'POST',
                body: { reason },
            }
        )

        return booking
    }

    return {
        fetchTransactionsList,
        fetchTransactionDetail,
        cancelTransaction,
    }
}
