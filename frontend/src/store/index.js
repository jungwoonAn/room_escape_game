import { configureStore } from '@reduxjs/toolkit'
import auth from './authSlice.js'
import game from './gameSlice.js'

export const store = configureStore({ reducer: { auth, game } })
