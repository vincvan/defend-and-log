package main

import (
	"log/slog"
	"net/http"
	"os"
)

func newLogger() *slog.Logger {
	level := slog.LevelInfo
	if os.Getenv("LOG_LEVEL") == "DEBUG" {
		level = slog.LevelDebug
	}
	return slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: level}))
}

func healthHandler(w http.ResponseWriter, _ *http.Request) {
	w.WriteHeader(http.StatusOK)
}

func authDenied(logger *slog.Logger, reqID, ip string) {
	logger.Warn("authz.denied", "request_id", reqID, "source_ip", ip, "outcome", "denied")
}
