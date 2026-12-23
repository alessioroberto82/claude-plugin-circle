package files

import (
	"context"
	"fmt"
	"io"
	"net/http"
	"os"
)

type Handler struct {
	Root string
}

func (h *Handler) Health(w http.ResponseWriter, _ *http.Request) {
	fmt.Fprintln(w, "ok")
}

func (h *Handler) Index(w http.ResponseWriter, r *http.Request) {
	entries, _ := os.ReadDir(h.Root)
	for _, entry := range entries {
		fmt.Fprintln(w, entry.Name())
	}
}

func copyWithContext(ctx context.Context, dst io.Writer, src io.Reader) error {
	buf := make([]byte, 32*1024)
	for {
		if err := ctx.Err(); err != nil {
			return fmt.Errorf("copy cancelled: %w", err)
		}
		n, err := src.Read(buf)
		if n > 0 {
			if _, werr := dst.Write(buf[:n]); werr != nil {
				return fmt.Errorf("write: %w", werr)
			}
		}
		if err == io.EOF {
			return nil
		}
		if err != nil {
			return fmt.Errorf("read: %w", err)
		}
	}
}
