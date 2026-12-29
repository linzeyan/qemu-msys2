// Command pack writes the files that pack/qemu.sh has unpacked into one zip file for vm.exe.
package main

import (
	"archive/zip"
	"compress/flate"
	"fmt"
	"io"
	"io/fs"
	"log"
	"os"
	"strings"
)

func main() {
	log.SetFlags(0)
	if len(os.Args) != 3 {
		log.Fatal("usage: pack QEMU_DIR OUT.zip")
	}
	if err := pack(os.DirFS(os.Args[1]), os.Args[2]); err != nil {
		log.Fatal(err)
	}
}

func pack(src fs.FS, out string) error {
	f, err := os.Create(out)
	if err != nil {
		return err
	}
	defer f.Close()
	z := zip.NewWriter(f)
	z.RegisterCompressor(zip.Deflate, func(w io.Writer) (io.WriteCloser, error) {
		return flate.NewWriter(w, flate.BestCompression)
	})
	var files, total int64
	err = fs.WalkDir(src, ".", func(name string, e fs.DirEntry, err error) error {
		if err != nil || e.IsDir() {
			return err
		}
		n, err := add(z, src, name)
		files++
		total += n
		return err
	})
	if err != nil {
		return err
	}
	if err := z.Close(); err != nil {
		return err
	}
	fmt.Printf("%s: %d files, %d MB unpacked\n", out, files, total>>20)
	return f.Close()
}

func add(z *zip.Writer, src fs.FS, name string) (int64, error) {
	in, err := src.Open(name)
	if err != nil {
		return 0, err
	}
	defer in.Close()
	// Windows looks for DLLs next to the program. Without a time the zip is the same every time.
	w, err := z.CreateHeader(&zip.FileHeader{Name: strings.TrimPrefix(name, "bin/"), Method: zip.Deflate})
	if err != nil {
		return 0, err
	}
	return io.Copy(w, in)
}
