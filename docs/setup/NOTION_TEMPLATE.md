# Notion Master Template Setup Guide

To allow users to easily use the Vocal Chain Agent, you must provide a public Notion Template that they can duplicate. This template will contain the pre-configured "Requests" and "Vocal Chains" databases.

## 1. Create the Master Page

1. Create a new Page in your Notion workspace named **"Vocal Chain Agent - Workspace"**.
2. Add a customized icon (e.g., a microphone or robot).

## 2. Create the "Requests" Database

1. Inside the page, type `/database` and select **Inline**. Name it **"Requests"**.
2. **Properties**:
   - `Name` (Title): The name of the track/artist.
   - `Genre` (Select): Pop, Hip Hop, Rock, etc.
   - `Vibe` (Text): Description of the desired sound.
   - `Status` (Status): Options: **New** (Default), **Processing**, **Done**, **Error**.

## 3. Create the "Vocal Chains" Database

1. Inside the page, type `/database` and select **Inline**. Name it **"Vocal Chains"**.
2. **Properties**:
   - `Name` (Title): Step Name (e.g., "Corrective EQ").
   - `Chain ID` (Text): Links the step to the Request ID.
   - `Order` (Number): 1, 2, 3...
   - `Plugin` (Text): Name of the VST.
   - `Settings` (Text): Detailed settings.
   - `Why` (Text): Reasoning for the step.

## 4. Publish to Web

1. Click **Share** in the top right.
2. Toggle **Publish** to ON.
3. Ensure **"Allow duplication as template"** is CHECKED.
4. **Copy the link**.

## 5. Update the App

1. Open `static/setup.html`.
2. Find the "Duplicate Template" link placeholder.
3. Replace `#` with your new Notion Template Link.
4. Re-build the app (`uv run pyinstaller ...`).
