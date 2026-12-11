package reservation;

/** One booking row. */
public class Reservation {
    public final String pnr;
    public final String passengerName;
    public final int trainNo;
    public final String trainName;
    public final String classType;
    public final String journeyDate;
    public final String source;
    public final String destination;

    public Reservation(String pnr, String passengerName, int trainNo, String trainName,
                       String classType, String journeyDate, String source, String destination) {
        this.pnr = pnr;
        this.passengerName = passengerName;
        this.trainNo = trainNo;
        this.trainName = trainName;
        this.classType = classType;
        this.journeyDate = journeyDate;
        this.source = source;
        this.destination = destination;
    }

    public String toDetails() {
        return "PNR:            " + pnr + "\n"
                + "Passenger:      " + passengerName + "\n"
                + "Train:          " + trainNo + " - " + trainName + "\n"
                + "Class:          " + classType + "\n"
                + "Date of journey: " + journeyDate + "\n"
                + "From:           " + source + "\n"
                + "To:             " + destination;
    }
}
