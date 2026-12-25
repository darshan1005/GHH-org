import { useEffect, useMemo } from "react";
import { TitleHeader } from "../Title-Header/TitleHeader";
import { Box, useTheme } from "@mui/material";
import { Chrono } from "react-chrono";
import "react-chrono/dist/style.css";
import timeLine from "../../Content/Timeline.json";
import { initializeAOS } from "../Animations/aos";

export const TimeLine = () => {
  const theme = useTheme();

  const timelineItems = useMemo(() => {
    return timeLine.events.map((event) => ({
      ...event,
      media: {
        type: "IMAGE",
        source: {
          url: `${event.media.source.url}`,
        },
        loading: "lazy",
      },
    }));
  }, []);

  useEffect(() => {
    initializeAOS();
  }, []);

  return (
    <>
      <Box
        component={"section"}
        sx={{ display: "grid", placeItems: "center" }}
        data-aos="fade-in"
      >
        <TitleHeader title={"Time Line"} />
        <Box
          sx={{
            width: { xs: "95%", md: "80%" },
            maxWidth: "1100px",
            mx: "auto",
            pb: 4,
            "& [data-timeline-wrapper], & .timeline-main-wrapper": {
              height: "auto !important",
              maxHeight: "none !important",
              overflow: "visible !important",
            },
          }}
        >
          <Chrono
            items={timelineItems}
            mode="VERTICAL_ALTERNATING"
            useReadMore
            disableToolbar
            scrollable={false}
            cardHeight="auto"
            timelineHeight="auto"
            enableBreakPoint
            verticalBreakPoint={600}
            theme={{
              primary: theme.palette.primary.main,
              secondary: theme.palette.secondary.main,
              cardBgColor: theme.palette.background.main,
              cardTitleColor: theme.palette.text.primary,
              cardSubtitleColor: theme.palette.text.secondary,
              cardDetailsColor: theme.palette.text.primary,
              titleColor: theme.palette.text.primary,
              titleColorActive: theme.palette.primary.contrastText,
            }}
          />
        </Box>
      </Box>
    </>
  );
};
