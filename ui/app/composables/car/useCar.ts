
import { API_ENDPOINTS } from '~/utils/api/api'
import type { Car } from '~/utils/types/fleet'


let carRequests = new Map<string, Promise<Car>>()

export const useCar = () => {
    const { apiFetch } = useApiFetch()

    const fetchCar = async (
        carId: string,
        { force = false }: { force?: boolean } = {}
    ): Promise<Car> => {
        // Share only an in-flight request; later calls always get current data.
        const existingRequest = carRequests.get(carId)
        if (!force && existingRequest) {
            return existingRequest
        }

        // 3. Fetch
        const request = apiFetch<Car>(
            API_ENDPOINTS.CARS.DETAIL(carId)
        )
            .finally(() => {
            carRequests.delete(carId)
            })

        carRequests.set(carId, request)

        return request
    }

    const createCar = async (form: {
        brand: string
        model: string
        year: number | null
        car_type: string | null
        price_per_day: number | null
        transmission: string
        engine: string
        fuel_type: string
        seats: number | null
        note: string
        status: string
        features: string[]
        meta: {
            primary_image: string | null
            images: string[]
        }
    }) => {
        const response = await apiFetch<Car>(
            API_ENDPOINTS.CARS.CREATE,
            {
                method: 'POST',
                body: form,
            }
        )

        return response
    }

    // Update car
    const updateCar = async (
        carId: string,
        form: Partial<{
            brand: string
            model: string
            year: number | null
            car_type: string | null
            price_per_day: number | null
            transmission: string
            engine: string
            fuel_type: string
            seats: number | null
            note: string
            status: string
            features: string[]
            meta: {
                primary_image: string | null
                images: string[]
            }
            deleted_images: string[]
        }>
    ): Promise<Car> => {
        const response = await apiFetch<Car>(
            API_ENDPOINTS.CARS.UPDATE(carId),
            {
                method: 'PATCH',
                body: form,
            }
        )

        return response
    }

    const deleteCar = async (carId: string): Promise<void> => {
        await apiFetch(
            API_ENDPOINTS.CARS.DELETE(carId),
            {
                method: 'DELETE',
            }
        )

    }

    return {
        createCar,
        updateCar,
        fetchCar,
        deleteCar,
    }

}
