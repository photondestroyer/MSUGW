options (warn = -1)

library(dplyr)
library(lubridate)
library(readr)
library(sf)
library(ggplot2)
library(zoo)
library(readr)

# set working directory 
setwd("C:/Folder")

# read shape file of All the observation well locations
wells <-
  st_read('SHP/Shapefile.shp',
          quiet = TRUE)
mrc.months <- c(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)

# prepare data for MRC calculations
# The input data are the csv files for wells which has daily GWL and ppt values
for (id in wells[['SiteNo']]) {
  data <- read.csv(paste0('ALL-DATA/', id, '-ALL_new.csv'))
  data[['Date']] <- as.Date(data[['Date']])
  mrc.data <- data %>% dplyr::select(c("Date", "GWL", "ppt"))
  mrc.data <- mrc.data %>% filter(month(Date) %in% mrc.months)
  ref.date <- mrc.data[['Date']][1]
  mrc.data[['Date']] <-
    as.numeric(difftime(mrc.data[['Date']], ref.date, units = 'days'))
  mrc.data[['ppt']] <- cumsum(mrc.data[['ppt']])
  mrc.data[['Date']] <- as.integer(mrc.data[['Date']])
  names(mrc.data) <- c("Time", "H", "ppt")
  rownames(mrc.data) <- NULL
  write.csv(mrc.data,
            paste0('MRC-DATA/', id, '-MRC-DATA.csv'),
            row.names = FALSE)
  print(id)
}
