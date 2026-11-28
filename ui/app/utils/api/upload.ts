export const uploadFile = async (file: File, isPrivateDocument = false) => {
    const { apiFetch } = useApiFetch()

    const fd = new FormData()
    fd.append('file', file)

    const endpoint = isPrivateDocument ? '/uploads/id-documents/' : '/uploads/'
    const res = await apiFetch<{ url: string }>(endpoint, {
        method: 'POST',
        body: fd,
    })

    return res.url
}
