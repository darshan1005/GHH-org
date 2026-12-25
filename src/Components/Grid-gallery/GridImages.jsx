"use client";
import { ImageGallery } from "react-image-grid-gallery";
import imagesArray from "../../Content/Gallery.json";
import { TitleHeader } from "../Title-Header/TitleHeader";
import { Box } from "@mui/material";

export const GridImages = () => {
  return (
    <>
      <Box component="section">
        <TitleHeader title={"Gallery"} />
        <Box sx={{ padding: "0 10px 10px" }}>
          <ImageGallery
            imagesData={imagesArray.images.map((img, index) => ({
              ...img,
              id: img.id || index + 1,
            }))}
            columnWidth={230}
            gapSize={14}
          />
        </Box>
      </Box>
    </>
  );
};
