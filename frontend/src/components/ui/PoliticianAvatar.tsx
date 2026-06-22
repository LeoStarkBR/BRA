import React from 'react'

type Props = {
  name: string
  src?: string | null
  size?: number
}

export default function PoliticianAvatar({ name, src, size = 48 }: Props) {
  const initials = name.split(' ').map(s => s[0]).slice(0,2).join('').toUpperCase()
  return (
    <div style={{ width: size, height: size }} className="rounded-full bg-blue-500 flex items-center justify-center text-white font-semibold overflow-hidden">
      {src ? <img src={src} alt={name} className="w-full h-full object-cover" /> : <span>{initials}</span>}
    </div>
  )
}
