options(warn = -1)

library(dplyr)
library(readr)
library(lubridate)
library(ggplot2)
library(sf)

"%ni%" <- Negate("%in%")

# # set working directory 
setwd("C:/Folder")

# read shape file of All the observation well locations
wells <-   st_read('SHP/Shapefile.shp',
                       quiet = TRUE)
#Load MRC information derived from MRC-FIT.R
mrcs <-
  read_csv("MRC-FIT/MRC-INFO.csv")
sites <- c(wells[['SiteNo']])


for (id in sites) {
  # Load data for current site
  data <-
    read_csv(paste0("ALL-DATA/",
                    id,
                    "-ALL_new.csv"))
  data <-
    data %>% dplyr::select(c("Date",
                             "GWL",
                             "ppt"))
  # Calculate RpSy
  index <- which(mrcs[['ID']] == id)
  a <- mrcs[['INTERCEPT']][index]
  b <- mrcs[['SLOPE']][index]
  data <- data %>% mutate(DH =  a + b * GWL)
  data[['PRED']] <-  lag(data[['GWL']] - abs(data[['DH']]))
  data[['DIF']] <- data[['GWL']] - data[['PRED']]
  data[['DIF']] <- ifelse(data[['DIF']] < 0, 0, data[['DIF']])
  
  RpSy=data.frame(data$Date, data$DIF,data$ppt)
  colnames(RpSy)=c('Time','RpSy','PPT')
  # Write RpSy data to file
  write.csv(RpSy,
            paste0('RpSy/', id, '.csv'),
            row.names = FALSE)
  print(id)
}

