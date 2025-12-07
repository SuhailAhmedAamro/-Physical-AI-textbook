/**
 * Authentication API endpoints using Better Auth
 * Handles user login, registration, and session management
 */

const express = require('express');
const { betterAuth } = require('better-auth');
const { prismaAdapter } = require('better-auth/adapters/prisma');
const { PrismaClient } = require('@prisma/client');

const prisma = new PrismaClient();

const auth = betterAuth({
  database: prismaAdapter(prisma),
  emailAndPassword: {
    enabled: true,
    autoSignIn: false,
  },
  socialProviders: {
    google: {
      clientId: process.env.GOOGLE_CLIENT_ID,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET,
    },
    github: {
      clientId: process.env.GITHUB_CLIENT_ID,
      clientSecret: process.env.GITHUB_CLIENT_SECRET,
    },
  },
  baseURL: process.env.BETTER_AUTH_URL || 'http://localhost:3000',
  secret: process.env.BETTER_AUTH_SECRET,
});

const app = express();

// Auth routes
app.use('/api/auth', auth);

// Protected route example
app.get('/api/protected', auth.middleware, (req, res) => {
  res.json({
    message: 'This is a protected route',
    user: req.user,
  });
});

// User profile route
app.get('/api/user/profile', auth.middleware, async (req, res) => {
  try {
    const user = await prisma.user.findUnique({
      where: { id: req.user.id },
      include: {
        progress: true,
        preferences: true,
      },
    });

    if (!user) {
      return res.status(404).json({ error: 'User not found' });
    }

    res.json({
      id: user.id,
      email: user.email,
      name: user.name,
      progress: user.progress,
      preferences: user.preferences,
      createdAt: user.createdAt,
    });
  } catch (error) {
    console.error('Error fetching user profile:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// Update user progress
app.post('/api/user/progress', auth.middleware, async (req, res) => {
  try {
    const { moduleId, completed, score } = req.body;

    const progress = await prisma.progress.upsert({
      where: {
        userId_moduleId: {
          userId: req.user.id,
          moduleId: moduleId,
        },
      },
      update: {
        completed: completed,
        score: score,
        updatedAt: new Date(),
      },
      create: {
        userId: req.user.id,
        moduleId: moduleId,
        completed: completed,
        score: score,
      },
    });

    res.json(progress);
  } catch (error) {
    console.error('Error updating progress:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// Update user preferences
app.post('/api/user/preferences', auth.middleware, async (req, res) => {
  try {
    const { learningStyle, pace, language } = req.body;

    const preferences = await prisma.preferences.upsert({
      where: { userId: req.user.id },
      update: {
        learningStyle: learningStyle,
        pace: pace,
        language: language,
        updatedAt: new Date(),
      },
      create: {
        userId: req.user.id,
        learningStyle: learningStyle,
        pace: pace,
        language: language,
      },
    });

    res.json(preferences);
  } catch (error) {
    console.error('Error updating preferences:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

module.exports = app;
