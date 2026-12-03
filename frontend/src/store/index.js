import { configureStore } from '@reduxjs/toolkit'
import game from './gameSlice.js'

export const store = configureStore({ reducer: { game } })
