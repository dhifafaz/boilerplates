import dayjs from 'dayjs'
import relativeTime from 'dayjs/plugin/relativeTime'
import timezone from 'dayjs/plugin/timezone'
import utc from 'dayjs/plugin/utc'

dayjs.extend(relativeTime)
dayjs.extend(utc)
dayjs.extend(timezone)

export const formatDate = (date: string | Date, format = 'DD MMM YYYY') => dayjs(date).format(format)

export const formatDateTime = (date: string | Date) => dayjs(date).format('DD MMM YYYY HH:mm')

export const fromNow = (date: string | Date) => dayjs(date).fromNow()
